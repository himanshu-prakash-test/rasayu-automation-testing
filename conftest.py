import hashlib
import json
import os
import shutil
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Tuple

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


def _resolve_browser_name(pytest_config: Any) -> str:
    """Normalizes --browser (str locally, list[str] under pytest-playwright) and enforces 'chromium'."""
    try:
        raw_opt = pytest_config.getoption("--browser")
    except Exception:
        raw_opt = None
    if isinstance(raw_opt, (list, tuple)):
        selected = [str(b).strip().lower() for b in raw_opt if str(b).strip()]
        if not selected:
            browser_name = os.getenv("BROWSER", "chromium").strip().lower()
        elif len(selected) == 1:
            browser_name = selected[0]
        else:
            raise pytest.UsageError(f"Unsupported multi-browser selection '{selected}'. Only 'chromium' is supported.")
    elif raw_opt is None or str(raw_opt).strip() == "":
        browser_name = os.getenv("BROWSER", "chromium").strip().lower()
    else:
        browser_name = str(raw_opt).strip().lower()

    if browser_name != "chromium":
        raise pytest.UsageError(f"Unsupported browser '{browser_name}'. Only 'chromium' is supported.")
    return browser_name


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
    browser_name = _resolve_browser_name(request.config)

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


_ITEMS_BY_NODEID: Dict[str, Any] = {}
_ATTEMPT_SCREENSHOTS: Dict[Tuple[str, int, str], Optional[str]] = {}


def _scrub_repr_traceback(tb: Any) -> None:
    """Scrubs sensitive values inside pytest ReprTraceback entries."""
    if tb is None:
        return
    for entry in getattr(tb, "reprentries", []) or []:
        lines = getattr(entry, "lines", None)
        if isinstance(lines, list):
            entry.lines = [redact_sensitive_text(str(l)) for l in lines]
        reprfileloc = getattr(entry, "reprfileloc", None)
        if reprfileloc is not None and isinstance(getattr(reprfileloc, "message", None), str):
            reprfileloc.message = redact_sensitive_text(reprfileloc.message)
        reprlocals = getattr(entry, "reprlocals", None)
        if reprlocals is not None and isinstance(getattr(reprlocals, "lines", None), list):
            reprlocals.lines = [redact_sensitive_text(str(l)) for l in reprlocals.lines]


def _scrub_report_secrets(report: Any) -> None:
    """
    Sanitizes TestReport sections and failure representations BEFORE pytest terminal,
    pytest-html, and junitxml serialize them.
    """
    sections = getattr(report, "sections", None)
    if isinstance(sections, list):
        report.sections = [(sec_name, redact_sensitive_text(str(sec_content))) for sec_name, sec_content in sections]

    longrepr = getattr(report, "longrepr", None)
    if longrepr is None:
        return

    if isinstance(longrepr, str):
        report.longrepr = redact_sensitive_text(longrepr)
        return

    if isinstance(longrepr, tuple) and len(longrepr) == 3:
        path_s, line_no, msg_s = longrepr
        report.longrepr = (path_s, line_no, redact_sensitive_text(str(msg_s)))
        return

    reprcrash = getattr(longrepr, "reprcrash", None)
    if reprcrash is not None and isinstance(getattr(reprcrash, "message", None), str):
        reprcrash.message = redact_sensitive_text(reprcrash.message)

    _scrub_repr_traceback(getattr(longrepr, "reprtraceback", None))

    chain = getattr(longrepr, "chain", None)
    if isinstance(chain, list):
        for item_tuple in chain:
            if isinstance(item_tuple, tuple) and len(item_tuple) >= 2:
                _scrub_repr_traceback(item_tuple[0])
                crash = item_tuple[1]
                if crash is not None and isinstance(getattr(crash, "message", None), str):
                    crash.message = redact_sensitive_text(crash.message)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: Any, call: Any) -> Generator[None, Any, None]:
    """
    Sanitizes failure details and captures per-attempt validation screenshots
    (preserving failure evidence across retries for FlakeGuard analysis).
    """
    _ITEMS_BY_NODEID[item.nodeid] = item
    outcome: Any = yield
    report = outcome.get_result()
    _scrub_report_secrets(report)

    attempt_num = getattr(item, "execution_count", 1) or 1
    if report.when == "call" or (report.when in ("setup", "teardown") and (report.failed or report.skipped)):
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
            # Preserve per-attempt failure screenshot so a passing retry does not overwrite failure evidence
            if screenshot_path and report.failed and os.path.exists(screenshot_path):
                src_p = Path(screenshot_path)
                fail_copy = src_p.with_name(f"{src_p.stem}_attempt{attempt_num}_fail{src_p.suffix}")
                try:
                    shutil.copy2(src_p, fail_copy)
                    screenshot_path = str(fail_copy)
                except Exception:
                    pass
        _ATTEMPT_SCREENSHOTS[(report.nodeid, attempt_num, report.when)] = screenshot_path


def pytest_runtest_logreport(report: Any) -> None:
    """
    Records EVERY attempt (including initial RERUN failures followed by successful retries)
    after pytest-rerunfailures has resolved report.outcome and report.rerun.
    """
    _scrub_report_secrets(report)

    outcome_str = getattr(report, "outcome", "")
    is_rerun = outcome_str == "rerun"
    should_record = (
        report.when == "call"
        or (report.when in ("setup", "teardown") and (report.failed or report.skipped or is_rerun))
    )
    if not should_record:
        return

    item = _ITEMS_BY_NODEID.get(report.nodeid)
    if item is None:
        return

    attempt_num = getattr(report, "rerun", 0) + 1
    if is_rerun:
        status = "RERUN"
    elif report.passed:
        status = "PASS"
    elif report.failed:
        status = "FAIL"
    else:
        status = "SKIPPED"

    screenshot_path = _ATTEMPT_SCREENSHOTS.get((report.nodeid, attempt_num, report.when))
    reporter_plugin.record_test(
        item=item,
        report=report,
        status=status,
        screenshot_path=screenshot_path,
        duration=getattr(report, "duration", 0.0),
        attempt=attempt_num,
    )


def _finalize_junit_and_scrub(config: Any) -> None:
    """
    Enriches JUnit XML with FlakeGuard retry properties and <rerunFailure> nodes
    and scrubs any remaining sensitive values across XML output.
    """
    xmlpath = getattr(getattr(config, "option", None), "xmlpath", None)
    if not xmlpath:
        return
    xml_file = Path(str(xmlpath))
    if not xml_file.exists():
        return

    try:
        raw_xml = redact_sensitive_text(xml_file.read_text(encoding="utf-8"))
        root = ET.fromstring(raw_xml)
        by_classname_and_name: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
        for nodeid, attempts in reporter_plugin.attempt_events.items():
            # Format: path/file.py::ClassName::test_name or path/file.py::test_name
            parts = nodeid.split("::")
            test_name = parts[-1]
            mod_part = parts[0].replace("/", ".").replace("\\", ".")
            if mod_part.endswith(".py"):
                mod_part = mod_part[:-3]
            cls_part = f"{mod_part}.{parts[1]}" if len(parts) == 3 else mod_part
            by_classname_and_name[(cls_part, test_name)] = attempts

        changed = False
        enriched_keys: set[Tuple[str, str]] = set()
        for tc in reversed(root.findall(".//testcase")):
            key = (tc.attrib.get("classname", ""), tc.attrib.get("name", ""))
            if key in enriched_keys:
                continue
            attempts = by_classname_and_name.get(key)
            if not attempts:
                continue
            reruns = [a for a in attempts if a.get("status") == "RERUN"]
            if len(attempts) <= 1 and not reruns:
                continue
            enriched_keys.add(key)

            props = tc.find("properties")
            if props is None:
                props = ET.SubElement(tc, "properties")
            final_status = attempts[-1].get("status", "UNKNOWN")
            is_flaky = bool(reruns and final_status == "PASS")
            for pname, pval in (
                ("flaky", str(is_flaky).lower()),
                ("total_attempts", str(len(attempts))),
                ("retry_count", str(max(0, len(attempts) - 1))),
            ):
                prop = ET.SubElement(props, "property")
                prop.set("name", pname)
                prop.set("value", pval)

            for r in reruns:
                rf = ET.SubElement(tc, "rerunFailure")
                rf.set("message", redact_sensitive_text(r.get("error_message") or "Initial attempt failed before retry"))
                rf.set("type", "RerunFailure")
                rf.set("attempt", str(r.get("attempt", 1)))
                rf.text = redact_sensitive_text(r.get("stacktrace") or "")
            changed = True

        if changed or raw_xml != xml_file.read_text(encoding="utf-8"):
            ET.ElementTree(root).write(xml_file, encoding="utf-8", xml_declaration=True)
    except Exception as exc:
        print(f"[JUnit] Could not post-process JUnit XML ({type(exc).__name__}).")


def pytest_keyboard_interrupt(excinfo):
    """Mark session as interrupted when user stops execution via Ctrl+C."""
    os.environ["_PYTEST_INTERRUPTED"] = "1"


def _display_summary_popup(config, terminalreporter=None, was_interrupted: bool = False):
    """
    Finalizes HTML/FlakeGuard reports across all environments (including CI)
    and displays the interactive desktop summary popup on local workstation runs.
    """
    if getattr(config, "_summary_popup_handled", False):
        return
    config._summary_popup_handled = True

    if getattr(config.option, "collectonly", False):
        return

    # Always post-process JUnit XML and generate HTML/FlakeGuard reports cleanly (including in CI)
    _finalize_junit_and_scrub(config)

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

    if total == 0 and was_interrupted:
        total = 1

    try:
        summary = reporter_plugin.reporter.compile_summary()
        duration_str = summary.formatted_duration
    except Exception:
        duration_str = "0s"

    # Always finalize rich Playwright HTML report & FlakeGuard telemetry (safe & required in CI!)
    try:
        report_file = reporter_plugin.finalize_report(filename_prefix="rasayu_clinical_report")
    except Exception:
        report_file = str(Path("reports/latest_report.html").resolve())

    # Skip ONLY the native Tkinter GUI popup in CI/headless environments
    force_popup = os.environ.get("FORCE_POPUP", "").strip().lower() in ("1", "true", "yes")
    is_ci = os.environ.get("CI", "").strip().lower() in ("true", "1", "yes")
    is_github_actions = os.environ.get("GITHUB_ACTIONS", "").strip().lower() in ("true", "1")
    is_headless_linux = sys.platform.startswith("linux") and not os.environ.get("DISPLAY")

    if (is_ci or is_github_actions or is_headless_linux) and not force_popup:
        print("\n[CI/CD] Non-interactive CI/headless environment detected. Summary popup bypassed.")
        return

    # Display styled desktop summary popup (HTML report opens when user clicks 'View HTML Report')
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



