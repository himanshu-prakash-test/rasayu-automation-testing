import re
from typing import Optional
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.base.base_page import BasePage
    from shared_tools.utils.env_config import config, sanitize_url_for_log
except ImportError:
    from base.base_page import BasePage
    from utils.env_config import config, sanitize_url_for_log


class LoginPage(BasePage):
    """Page Object for the Django Grappelli admin login page and SSO redirection."""

    def __init__(self, page: Page):
        super().__init__(page, context_name="LoginPage")

    @property
    def username_input(self) -> Locator:
        return self.page.locator("#id_username, input[name='username']")

    @property
    def password_input(self) -> Locator:
        return self.page.locator("#id_password, input[name='password']")

    @property
    def submit_button(self) -> Locator:
        return self.page.locator("input[type='submit'], button[type='submit'], .grp-button.grp-default")

    @property
    def error_message(self) -> Locator:
        return self.page.locator("p.errornote, ul.errorlist, .grp-errors, .alert-danger")

    @property
    def sso_redirect_trigger(self) -> Locator:
        """The redirect icon on the right-most side near 'View site' (#grp-sso-trigger)."""
        return self.page.locator("#grp-sso-trigger, a[title='Open new app'], .grp-sso-item a").first

    def open(self) -> None:
        """Navigates to the portal login page."""
        self.navigate_to(config.base_url)
        self.wait_for_ready()

    def login(self, username: Optional[str] = None, password: Optional[str] = None) -> None:
        """Logs into the system with either provided or default environment credentials."""
        if self.sso_redirect_trigger.is_visible():
            self.logger.info("Already logged into administration dashboard.")
            return

        user = username if username is not None else config.admin_username
        pwd = password if password is not None else config.admin_password

        self.logger.info(f"Attempting login for user: '{user}'")
        self.safe_fill(self.username_input, user, "Username Field")
        self.safe_fill(self.password_input, pwd, "Password Field", mask_value=True)
        self.safe_click(self.submit_button, "Log In Button")
        self.wait_for_ready()

    @property
    def protected_ui_marker(self) -> Locator:
        """Protected clinical SPA UI elements only rendered for authenticated users."""
        css_shell = self.page.locator(
            "input[placeholder*='Search by name or ID' i], "
            "a[href='/patients'], "
            "a[href='/masters'], "
            "a[title='Master Management'], "
            ".ant-layout-sider"
        )
        return css_shell.or_(self.page.get_by_text("Patient List"))

    @property
    def unauthenticated_form_marker(self) -> Locator:
        """Login prompt elements indicating an expired or unauthenticated session."""
        return self.page.locator(
            "#id_username, input[name='username'], input[name='password'], button:has-text('Sign in'), button:has-text('Log in')"
        )

    def verify_protected_auth_api(self, timeout_ms: int = 8000) -> bool:
        """
        Validates session state against protected endpoint GET /api/v1/auth/me.
        Returns True only on HTTP 2xx JSON containing a non-empty user payload.
        Never exposes cookies, JWTs, or user secrets in logs.
        """
        main_base = config.main_app_url.rstrip("/")
        me_url = f"{main_base}/api/v1/auth/me"

        try:
            if self.page.url.startswith(main_base):
                result = self.page.evaluate(
                    """async (url) => {
                        try {
                            const resp = await fetch(url, {
                                method: 'GET',
                                credentials: 'include',
                                headers: { 'Accept': 'application/json' }
                            });
                            if (!resp.ok) return { ok: false, status: resp.status };
                            const data = await resp.json().catch(() => null);
                            return { ok: Boolean(data && data.user), status: resp.status };
                        } catch (err) {
                            return { ok: false, status: 0 };
                        }
                    }""",
                    me_url,
                )
                if isinstance(result, dict):
                    status = result.get("status", 0)
                    authenticated = bool(result.get("ok"))
                    self.logger.info(f"Auth API check (GET /api/v1/auth/me): status={status}, authenticated={authenticated}")
                    return authenticated
        except Exception:
            pass

        try:
            resp = self.page.context.request.get(
                me_url,
                timeout=timeout_ms,
                headers={"Accept": "application/json"},
            )
            authenticated = False
            if resp.ok:
                try:
                    data = resp.json()
                    authenticated = isinstance(data, dict) and bool(data.get("user"))
                except Exception:
                    authenticated = False
            self.logger.info(
                f"Auth API context check (GET /api/v1/auth/me): status={resp.status}, authenticated={authenticated}"
            )
            return authenticated
        except Exception as exc:
            self.logger.warning(f"Auth API verification failed ({type(exc).__name__})")
            return False

    def is_main_app_authenticated(self, timeout_ms: int = 8000) -> bool:
        """
        Reliably checks whether the main clinical portal session is authenticated using:
        1. Absence of /login or /admin/login redirects and login inputs
        2. Presence of protected authenticated UI shell elements
        3. Valid HTTP 200 user response from protected GET /api/v1/auth/me
        """
        current_url = self.page.url.lower()
        if "/login" in current_url or "/admin/login" in current_url:
            self.logger.info("Session check detected login route redirect.")
            return False

        try:
            self.protected_ui_marker.or_(self.unauthenticated_form_marker).first.wait_for(
                state="visible",
                timeout=timeout_ms,
            )
        except Exception:
            pass

        current_url = self.page.url.lower()
        if "/login" in current_url or "/admin/login" in current_url:
            self.logger.info("Session check redirected to login page after load.")
            return False

        try:
            if self.unauthenticated_form_marker.first.is_visible():
                self.logger.info("Session check detected visible login form elements.")
                return False
        except Exception:
            pass

        try:
            ui_visible = self.protected_ui_marker.first.is_visible()
        except Exception:
            ui_visible = False

        if not ui_visible:
            self.logger.info("Session check did not find expected protected UI shell.")
            return False

        return self.verify_protected_auth_api(timeout_ms=timeout_ms)

    def verify_login_success(self) -> None:
        """Verifies that login succeeded and user redirected to the administration dashboard."""
        self.logger.info("Verifying login success")
        expect(self.page).not_to_have_url(re.compile(r".*/admin/login/.*"), timeout=10000)
        dashboard_header = self.page.locator(
            "h1:has-text('Site administration'), h1:has-text('Rasayu Ayurved Clinics')"
        ).first
        expect(dashboard_header).to_be_visible(timeout=10000)

    def redirect_to_main_website(self) -> None:
        """
        Redirects from Django admin to the main clinical website by clicking the redirect
        icon on the right-most side near 'View site' / 'Visit site' (#grp-sso-trigger).
        Performs SSO token exchange to authenticate into the main React web app.
        """
        self.logger.info("Locating redirect icon on right-most side near 'View site'...")
        expect(self.sso_redirect_trigger).to_be_visible(timeout=10000)

        # Get SSO code from Django admin
        try:
            sso_data = self.page.evaluate("""
                async () => {
                    const el = document.getElementById("grp-sso-trigger");
                    const endpoint = (el && el.dataset.ssoEndpoint) || '/rhcapi/sso-code/';
                    const csrf = document.cookie.split(';')
                        .map(c => c.trim())
                        .find(c => c.startsWith('csrftoken='))
                        ?.slice(10) || '';
                    const resp = await fetch(endpoint, {
                        method: 'POST',
                        headers: {
                            'Accept': 'application/json',
                            'X-CSRFToken': decodeURIComponent(csrf)
                        }
                    });
                    if (resp.ok) {
                        return await resp.json();
                    }
                    return null;
                }
            """)
        except Exception as e:
            self.logger.warning(f"Could not pre-fetch SSO code ({type(e).__name__})")
            sso_data = None

        # Click the redirect icon
        self.logger.info("Clicking SSO redirect icon (#grp-sso-trigger)...")
        if sso_data and sso_data.get("code"):
            code = sso_data["code"]
            redirect_url = sso_data.get("redirect_url", f"{config.main_app_url}/login")
            target_url = f"{redirect_url}?sso_code={code}"
            self.logger.info(f"Navigating to authenticated main website: {sanitize_url_for_log(target_url)}")
            # Wire target URL cleanly via argument binding (never interpolate sso_code in JS source or logs)
            self.page.evaluate(
                "(url) => { const el = document.getElementById('grp-sso-trigger'); if (el) el.href = url; }",
                target_url,
            )
            self.sso_redirect_trigger.click()
        else:
            self.sso_redirect_trigger.click()

        # Wait for client-side transition to /patients or /masters
        self.logger.info("Waiting for client-side authentication handoff...")
        try:
            expect(self.page).to_have_url(re.compile(r".*/(patients|masters).*"), timeout=25000)
        except Exception:
            self.logger.info("Client-side transition slow; checking storage and reloading...")
            has_storage_token = self.page.evaluate(
                "() => Boolean(localStorage.getItem('token') || localStorage.getItem('accessToken') || sessionStorage.getItem('token'))"
            )
            if has_storage_token:
                self.logger.info("Auth state detected in storage; navigating to /patients...")
                self.page.goto(f"{config.main_app_url.rstrip('/')}/patients", wait_until="domcontentloaded")
            else:
                self.logger.info("Reloading page to finalize authentication handoff...")
                self.page.reload(wait_until="domcontentloaded")
            try:
                expect(self.page).to_have_url(re.compile(r".*/(patients|masters).*"), timeout=25000)
            except Exception:
                self.logger.warning("SSO transition still pending; navigating directly to /masters...")
                self.page.goto(f"{config.main_app_url.rstrip('/')}/masters", wait_until="domcontentloaded")
                expect(self.page).to_have_url(re.compile(r".*/(patients|masters).*"), timeout=20000)

        # Ensure Patient/Master protected UI elements and auth API session are ready
        self.logger.info("Waiting for protected clinical UI and /api/v1/auth/me confirmation...")
        self.protected_ui_marker.first.wait_for(state="visible", timeout=25000)
        assert self.is_main_app_authenticated(timeout_ms=15000), (
            "SSO redirect completed URL transition, but protected UI or /api/v1/auth/me verification failed."
        )
        self.logger.info(f"Successfully landed on main website: {sanitize_url_for_log(self.page.url)}")

    def login_and_redirect_to_main_website(
        self, username: Optional[str] = None, password: Optional[str] = None
    ) -> None:
        """Full entry workflow: logs into Django admin and redirects to main website via redirect icon."""
        self.open()
        self.login(username=username, password=password)
        self.verify_login_success()
        self.redirect_to_main_website()

    def verify_login_failure(self, expected_substring: str = "Please enter the correct username and password") -> None:
        """Verifies that an error alert appears rejecting the invalid login attempt."""
        self.logger.info(f"Verifying login failure contains: '{expected_substring}'")
        expect(self.error_message.first).to_be_visible(timeout=5000)
        actual_text = self.error_message.first.inner_text()
        assert expected_substring.lower() in actual_text.lower(), (
            f"Expected '{expected_substring}' in '{actual_text}'"
        )

