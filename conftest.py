import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Generator, List, Optional

# Add project root, shared_tools, and module roots to sys.path
ROOT_DIR = Path(__file__).resolve().parent
SHARED_TOOLS_DIR = ROOT_DIR / "shared_tools"
TEST_DATA_DIR = ROOT_DIR / "test_data"
MASTER_MGMT_DIR = ROOT_DIR / "master_management"
TRANS_MGMT_DIR = ROOT_DIR / "transaction_management"

for p in (
    str(ROOT_DIR),
    str(SHARED_TOOLS_DIR),
    str(TEST_DATA_DIR),
    str(MASTER_MGMT_DIR),
    str(TRANS_MGMT_DIR),
):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest  # noqa: E402
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright  # noqa: E402

from shared_tools.utils.env_config import config, redact_sensitive_text  # noqa: E402
from shared_tools.auth.login_page import LoginPage  # noqa: E402
from shared_tools.components.navigation_menu import NavigationMenu  # noqa: E402
from shared_tools.popup.modal_handler import ModalDialogHandler  # noqa: E402
from shared_tools.popup.toast_handler import ToastHandler  # noqa: E402
from shared_tools.popup.confirmation_popup import ConfirmationPopup  # noqa: E402
from shared_tools.popup.summary_popup import show_summary_popup  # noqa: E402
from shared_tools.reporter import PytestReporterPlugin  # noqa: E402
from shared_tools.utils.screenshot_manager import (  # noqa: E402
    capture_test_screenshot,
    get_page_from_item,
    get_module_screenshots_dir,
    clear_module_screenshots_folders,
)

# Global session reporter plugin instance
reporter_plugin = PytestReporterPlugin(suite_title="Rasayu Clinical Portal Automation")


def pytest_addoption(parser):
    """Adds CLI flags for headed/headless mode and summary popup control."""
    existing_opts = [
        name
        for group in ([parser._anonymous] + parser._groups)
        for opt in group.options
        for name in opt.names()
    ]
    if "--headed" not in existing_opts:
        parser.addoption(
            "--headed",
            action="store_true",
            default=False,
            help="Run browser in visible (headed) GUI window mode."
        )
    if "--headless" not in existing_opts:
        parser.addoption(
            "--headless",
            action="store_true",
            default=False,
            help="Run browser in headless background mode."
        )
    if "--popup" not in existing_opts:
        parser.addoption(
            "--popup",
            action="store_true",
            default=False,
            help="Display desktop summary popup."
        )
    if "--browser" not in existing_opts:
        parser.addoption(
            "--browser",
            action="store",
            default=os.getenv("BROWSER", "chromium"),
            choices=["chromium"],
            help="Playwright browser engine (primary supported: chromium)."
        )


def pytest_sessionstart(session):
    """
    Session initialization hook.
    Per-module screenshot folders are cleared after collection in pytest_collection_modifyitems
    so parallel module runs never interfere with each other.
    """
    return


def pytest_collection_modifyitems(session, config, items):
    """
    1. Clears only the per-module screenshots/ folders belonging to the collected tests.
    2. Orders test execution so that positive test suites run first, followed by negative suites.
    """
    if not getattr(config.option, "collectonly", False) and items:
        clear_module_screenshots_folders(items, fallback_root=ROOT_DIR)

    positive_items = []
    negative_items = []

    for item in items:
        # Check marker or filename for negative classification
        is_neg = (
            item.get_closest_marker("negative") is not None
            or "_neg" in item.nodeid
            or "neg" in item.name.lower()
        )
        if is_neg:
            negative_items.append(item)
        else:
            positive_items.append(item)

    items[:] = positive_items + negative_items


@pytest.fixture(scope="session")
def playwright_instance():
    """Initializes Playwright engine."""
    with sync_playwright() as p:
        yield p


AUTH_DIR = ROOT_DIR / ".auth"
SESSION_AUTH_FILE = AUTH_DIR / "session_storage_state.json"
SESSION_META_FILE = AUTH_DIR / "session_meta.json"
SESSION_TTL_SECONDS = 7200


def _resolve_headless_mode(pytest_config: Any) -> bool:
    """Resolves browser mode cleanly: --headed > --headless > config.is_headless (HEADLESS env)."""
    if pytest_config.getoption("--headed"):
        return False
    if pytest_config.getoption("--headless"):
        return True
    return config.is_headless


def _get_chromium_launch_args(is_headless: bool) -> List[str]:
    """
    Returns secure Chromium launch arguments.
    - Never passes --disable-web-security.
    - Keeps Chromium sandboxing enabled by default across Windows and Linux.
    - Applies --no-sandbox only when CHROMIUM_NO_SANDBOX=true is explicitly configured.
    """
    args: List[str] = []
    if config.chromium_no_sandbox:
        print("[Browser Security] CHROMIUM_NO_SANDBOX=true configured; disabling Chromium sandbox via explicit override.")
        args.append("--no-sandbox")
    if config.chromium_disable_dev_shm_usage:
        args.append("--disable-dev-shm-usage")
    if is_headless:
        args.append("--disable-gpu")
    else:
        args.append("--start-maximized")
    return args


def _is_auth_cache_disabled() -> bool:
    return os.environ.get("DISABLE_AUTH_CACHE", "").strip().lower() in ("1", "true", "yes")


def _current_auth_fingerprint() -> dict:
    """Non-secret cache metadata digest tying cached auth state to environment & user."""
    user_digest = hashlib.sha256(config.admin_username.encode("utf-8")).hexdigest()[:16]
    return {
        "base_url": config.base_url.rstrip("/"),
        "main_app_url": config.main_app_url.rstrip("/"),
        "user_hash": user_digest,
    }


def _is_cached_auth_file_usable() -> bool:
    """Checks TTL (< 2h), JSON structure integrity, non-empty state, and environment fingerprint."""
    if not SESSION_AUTH_FILE.exists():
        return False
    try:
        file_age_seconds = time.time() - SESSION_AUTH_FILE.stat().st_mtime
        if file_age_seconds >= SESSION_TTL_SECONDS:
            return False

        raw_state = json.loads(SESSION_AUTH_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw_state, dict):
            return False
        if not (raw_state.get("cookies") or raw_state.get("origins")):
            return False

        if not SESSION_META_FILE.exists():
            return False
        meta = json.loads(SESSION_META_FILE.read_text(encoding="utf-8"))
        return meta == _current_auth_fingerprint()
    except Exception:
        return False


def _write_session_cache(ctx: BrowserContext) -> None:
    """Saves browser storage state and non-secret metadata digest when auth caching is enabled."""
    if _is_auth_cache_disabled():
        return
    try:
        AUTH_DIR.mkdir(parents=True, exist_ok=True)
        ctx.storage_state(path=str(SESSION_AUTH_FILE))
        SESSION_META_FILE.write_text(json.dumps(_current_auth_fingerprint(), indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"[Auth Cache] Could not persist session cache ({type(exc).__name__}).")


def _clear_session_cache() -> None:
    """Removes invalid or expired cached session files."""
    for path in (SESSION_AUTH_FILE, SESSION_META_FILE):
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass


@pytest.fixture(scope="session")
def browser(playwright_instance, request) -> Browser:
    """
    Launches Chromium browser with secure sandbox & TLS defaults.
    Honors --headed / --headless CLI flags and HEADLESS env var (headless by default).
    """
    is_headless = _resolve_headless_mode(request.config)
    browser_name = (request.config.getoption("--browser") or os.getenv("BROWSER", "chromium")).strip().lower()
    if browser_name != "chromium":
        raise pytest.UsageError(f"Unsupported browser '{browser_name}'. Only 'chromium' is supported.")

    # Sync reporter environment metadata cleanly
    reporter_plugin.reporter.set_environment(
        browser=browser_name.capitalize(),
        mode=(
            f"Headless ({config.viewport_width}x{config.viewport_height})"
            if is_headless
            else "Headed (Maximized)"
        ),
    )

    # Allow configuring SLOW_MO via environment variable (default: 0 headless, 50ms headed)
    env_slow_mo = os.getenv("SLOW_MO")
    if env_slow_mo is not None and env_slow_mo.isdigit():
        slow_mo_val = int(env_slow_mo)
    else:
        slow_mo_val = 0 if is_headless else 50

    launch_args = _get_chromium_launch_args(is_headless=is_headless)
    b = playwright_instance.chromium.launch(
        headless=is_headless,
        slow_mo=slow_mo_val,
        args=launch_args,
    )
    yield b
    b.close()


@pytest.fixture(scope="session")
def session_storage_state(browser: Browser) -> Optional[str]:
    """
    Session-level authentication: logs in once at session start and saves
    cookies/localStorage tokens to session_storage_state.json so individual test
    contexts can reuse the authenticated session safely.
    """
    if _is_auth_cache_disabled():
        return None

    AUTH_DIR.mkdir(parents=True, exist_ok=True)

    # Reuse existing storage state only if fresh (< 2h), intact JSON, and matching target env/user
    if _is_cached_auth_file_usable():
        return str(SESSION_AUTH_FILE)

    _clear_session_cache()
    ctx = None
    try:
        ctx = browser.new_context(
            base_url=config.base_url,
            ignore_https_errors=config.ignore_https_errors,
        )
        p = ctx.new_page()
        lp = LoginPage(p)
        lp.open()
        lp.login(config.admin_username, config.admin_password)
        lp.verify_login_success()
        lp.redirect_to_main_website()

        _write_session_cache(ctx)
        return str(SESSION_AUTH_FILE) if SESSION_AUTH_FILE.exists() else None
    except Exception as e:
        print(f"\n[Auth Cache] Session pre-auth notice: {redact_sensitive_text(str(e))}. Will authenticate on demand.")
        return None
    finally:
        if ctx is not None:
            try:
                ctx.close()
            except Exception:
                pass


@pytest.fixture(scope="function")
def context(browser: Browser, request, session_storage_state: Optional[str]) -> BrowserContext:
    """Creates an isolated browser context per test, pre-hydrated with validated session auth state."""
    is_headless = _resolve_headless_mode(request.config)
    storage = None
    if not _is_auth_cache_disabled():
        if _is_cached_auth_file_usable():
            storage = str(SESSION_AUTH_FILE)
        elif session_storage_state and os.path.exists(session_storage_state) and _is_cached_auth_file_usable():
            storage = session_storage_state

    ctx = browser.new_context(
        storage_state=storage,
        base_url=config.base_url,
        viewport=None if not is_headless else {"width": config.viewport_width, "height": config.viewport_height},
        no_viewport=True if not is_headless else False,
        ignore_https_errors=config.ignore_https_errors,
    )
    yield ctx
    ctx.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Page:
    """Provides a fresh browser page."""
    p = context.new_page()
    p.set_default_timeout(config.browser_timeout)
    yield p
    p.close()


@pytest.fixture(scope="function")
def login_page(page: Page) -> LoginPage:
    """Provides an initialized LoginPage object."""
    return LoginPage(page)


@pytest.fixture(scope="function")
def authenticated_page(page: Page, login_page: LoginPage, context: BrowserContext, session_storage_state: Optional[str]) -> Page:
    """
    Yields a reliably authenticated session page.
    Fast Path: verifies cached session against protected UI elements AND GET /api/v1/auth/me.
    Fallback Path: evicts invalid/expired cache, clears stale session state, performs fresh SSO login,
    and refreshes storage state (unless DISABLE_AUTH_CACHE is enabled).
    """
    had_cached_attempt = not _is_auth_cache_disabled() and _is_cached_auth_file_usable()
    if had_cached_attempt:
        target_url = f"{config.main_app_url.rstrip('/')}/patients"
        try:
            page.goto(target_url, wait_until="domcontentloaded", timeout=15000)
            if login_page.is_main_app_authenticated(timeout_ms=8000):
                return page
            print("[Auth Cache] Cached session failed protected API/UI validation; evicting cache and re-authenticating.")
        except Exception as exc:
            print(f"[Auth Cache] Cached session check failed ({type(exc).__name__}); evicting cache.")
        _clear_session_cache()
        try:
            context.clear_cookies()
            page.evaluate("() => { try { localStorage.clear(); sessionStorage.clear(); } catch (e) {} }")
        except Exception:
            pass

    # Fallback: full authentication flow (resilient against missing or expired sessions)
    login_page.open()
    if not login_page.sso_redirect_trigger.is_visible():
        login_page.login(config.admin_username, config.admin_password)
        login_page.verify_login_success()
    login_page.redirect_to_main_website()

    _write_session_cache(context)

    return page


@pytest.fixture(scope="function")
def nav_menu(page: Page) -> NavigationMenu:
    return NavigationMenu(page)


@pytest.fixture(scope="function")
def modal_handler(page: Page) -> ModalDialogHandler:
    return ModalDialogHandler(page)


@pytest.fixture(scope="function")
def toast_handler(page: Page) -> ToastHandler:
    return ToastHandler(page)


@pytest.fixture(scope="function")
def confirmation_popup(page: Page) -> ConfirmationPopup:
    return ConfirmationPopup(page)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: Any, call: Any) -> Generator[None, Any, None]:
    """
    Captures test outcome per test case, takes visual validation screenshots
    upon completion of each test case (named by Test Case ID, with a 100-file ceiling),
    and records detailed execution metadata into the HTML reporter plugin.
    """
    outcome: Any = yield
    report = outcome.get_result()

    # Capture when test execution finishes or if setup failed / skipped
    if report.when == "call" or (report.when == "setup" and (report.failed or report.skipped)):
        status = "PASS" if report.passed else "FAIL" if report.failed else "SKIPPED"

        screenshot_path = None
        page_fixture = get_page_from_item(item)
        if page_fixture:
            screenshots_dir = get_module_screenshots_dir(item, fallback_root=ROOT_DIR)
            screenshot_path = capture_test_screenshot(
                item=item,
                page=page_fixture,
                screenshots_dir=screenshots_dir,
                max_limit=100,
            )

        reporter_plugin.record_test(
            item=item,
            report=report,
            status=status,
            screenshot_path=screenshot_path,
            duration=getattr(report, "duration", 0.0),
        )


def pytest_keyboard_interrupt(excinfo):
    """Mark session as interrupted when user stops execution via Ctrl+C."""
    os.environ["_PYTEST_INTERRUPTED"] = "1"


def _display_summary_popup(config, terminalreporter=None, was_interrupted: bool = False):
    """
    Displays the styled execution summary popup window upon test completion or early termination.
    Guarded to run only once per session.
    """
    if getattr(config, "_summary_popup_handled", False):
        return
    config._summary_popup_handled = True

    if getattr(config.option, "collectonly", False):
        return

    # In remote headless CI/CD runners (e.g. GitHub Actions, headless Linux), skip GUI popup to prevent runner hang.
    # On local Windows/macOS developer workstations, show the desktop summary popup.
    force_popup = os.environ.get("FORCE_POPUP", "").strip().lower() in ("1", "true", "yes")
    is_ci = os.environ.get("CI", "").strip().lower() in ("true", "1", "yes")
    is_github_actions = os.environ.get("GITHUB_ACTIONS", "").strip().lower() in ("true", "1")
    is_headless_linux = sys.platform.startswith("linux") and not os.environ.get("DISPLAY")

    if (is_ci or is_github_actions or is_headless_linux) and not force_popup:
        print("\n[CI/CD] Non-interactive CI/headless environment detected. Summary popup bypassed.")
        return

    # Check if interrupted via keyboard (Ctrl+C)
    if os.environ.pop("_PYTEST_INTERRUPTED", None) == "1":
        was_interrupted = True

    results = list(getattr(reporter_plugin.reporter, "results", []))
    passed = sum(1 for r in results if "PASS" in r.status.upper())
    failed = sum(1 for r in results if "FAIL" in r.status.upper())
    skipped = sum(1 for r in results if "SKIP" in r.status.upper())

    # Fallback to terminalreporter stats if custom reporter was interrupted before recording
    term = terminalreporter or getattr(config, "_terminalreporter", None)
    if term and hasattr(term, "stats"):
        term_passed = len([r for r in term.stats.get("passed", []) if getattr(r, "when", "") == "call"])
        term_failed = len([r for r in term.stats.get("failed", []) + term.stats.get("error", []) if getattr(r, "when", "") in ("call", "setup")])
        term_skipped = len([r for r in term.stats.get("skipped", []) if getattr(r, "when", "") in ("call", "setup")])
        if (term_passed + term_failed + term_skipped) > len(results):
            passed = max(passed, term_passed)
            failed = max(failed, term_failed)
            skipped = max(skipped, term_skipped)

    total = len(results)
    if total < (passed + failed + skipped):
        total = passed + failed + skipped

    failed_tests = [r.name for r in results if "FAIL" in r.status.upper()]
    if was_interrupted:
        failed_tests.append("Execution Stopped / Interrupted by User")

    # If 0 tests completed but user stopped execution, report total as 1 (interrupted test)
    if total == 0 and was_interrupted:
        total = 1

    try:
        summary = reporter_plugin.reporter.compile_summary()
        duration_str = summary.formatted_duration
    except Exception:
        duration_str = "0s"

    # Finalize rich Playwright HTML report
    try:
        report_file = reporter_plugin.finalize_report(filename_prefix="rasayu_clinical_report")
    except Exception:
        report_file = str(Path("reports/latest_report.html").resolve())

    # Display styled desktop summary popup (HTML report opens when user clicks '🌐 View HTML Report')
    try:
        show_summary_popup(
            total=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration_str=duration_str,
            failed_tests=failed_tests,
            suite_title="RASAYU CLINICAL PORTAL AUTOMATION",
            report_path=report_file,
        )
    except BaseException as exc:
        print(f"\n[POPUP] Execution popup finished or closed ({exc}).")


@pytest.hookimpl(trylast=True)
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Triggered upon normal or early test session summary completion."""
    config._terminalreporter = terminalreporter
    was_interrupted = exitstatus in (1, 2, 3) or getattr(terminalreporter, "interrupted", False) or os.environ.get("_PYTEST_INTERRUPTED") == "1"
    _display_summary_popup(config, terminalreporter=terminalreporter, was_interrupted=was_interrupted)


def pytest_unconfigure(config):
    """
    Guaranteed teardown hook: ensures summary popup displays even if the user
    abruptly terminates the test run early (Ctrl+C, SIGINT, or system kill).
    """
    was_interrupted = os.environ.get("_PYTEST_INTERRUPTED") == "1" or getattr(config, "_interrupted_by_user", False)
    _display_summary_popup(config, was_interrupted=was_interrupted)



