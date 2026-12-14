from typing import Optional, Union
from playwright.sync_api import Page, Locator, expect
try:
    from shared_tools.utils.logger import get_logger
    from shared_tools.utils.env_config import config, is_sensitive_key, sanitize_url_for_log
except ImportError:
    from utils.logger import get_logger
    from utils.env_config import config, is_sensitive_key, sanitize_url_for_log


class BasePage:
    """Base class for all Page Objects providing resilient actions and explicit waiting."""

    def __init__(self, page: Page, context_name: str = "BasePage"):
        self.page = page
        self.logger = get_logger(context_name)

    def navigate_to(self, url: str) -> None:
        """Navigates to an absolute or relative URL."""
        self.logger.info(f"Navigating to: {sanitize_url_for_log(url)}")
        self.page.goto(url, wait_until="domcontentloaded")

    def safe_click(self, locator: Union[Locator, str], description: Optional[str] = None) -> None:
        """Scrolls into view, waits for visibility, and clicks the element."""
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        desc = description or (locator if isinstance(locator, str) else "element")
        self.logger.info(f"Clicking: {desc}")

        first_el = target.first
        first_el.scroll_into_view_if_needed()
        expect(first_el).to_be_visible(timeout=10000)
        expect(first_el).to_be_enabled(timeout=10000)
        first_el.click()

    def safe_fill(
        self,
        locator: Union[Locator, str],
        value: str,
        description: Optional[str] = None,
        mask_value: Optional[bool] = None,
    ) -> None:
        """Clears and fills text into an input element."""
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        desc = description or (locator if isinstance(locator, str) else "input")
        should_mask = (
            mask_value
            if mask_value is not None
            else is_sensitive_key(desc) or (isinstance(locator, str) and is_sensitive_key(locator))
        )
        admin_pwd = getattr(config, "admin_password", "")
        if should_mask or (admin_pwd and len(admin_pwd) >= 3 and admin_pwd in str(value)):
            preview = "***REDACTED***"
        else:
            preview = value if len(value) <= 25 else value[:25] + "..."
        self.logger.info(f"Entering text in {desc}: '{preview}'")

        first_el = target.first
        first_el.scroll_into_view_if_needed()
        expect(first_el).to_be_visible(timeout=10000)
        first_el.fill("")
        first_el.fill(value)

    def safe_select(self, locator: Union[Locator, str], label_or_value: str, description: Optional[str] = None) -> None:
        """Selects an option from a <select> dropdown by visible label or value."""
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        desc = description or "dropdown"
        self.logger.info(f"Selecting '{label_or_value}' in {desc}")

        first_el = target.first
        first_el.scroll_into_view_if_needed()
        expect(first_el).to_be_visible(timeout=10000)
        try:
            first_el.select_option(label=label_or_value)
        except Exception:
            first_el.select_option(value=label_or_value)

    def wait_for_spinners_to_settle(self, timeout_ms: int = 15000) -> None:
        """Waits for Ant Design skeletons and loading spinners to detach cleanly."""
        try:
            self.page.wait_for_selector(
                ".ant-skeleton, .ant-spin-spinning, .spinner-border, .loading-indicator",
                state="detached",
                timeout=timeout_ms,
            )
        except Exception:
            pass

    def select_grappelli_autocomplete(self, input_locator: Union[Locator, str], search_text: str) -> None:
        """Handles Django Grappelli UI autocomplete dropdowns using explicit visibility waits."""
        target = self.page.locator(input_locator) if isinstance(input_locator, str) else input_locator
        self.logger.info(f"Selecting '{search_text}' in Grappelli autocomplete")

        first_el = target.first
        first_el.click()
        first_el.fill(search_text)

        option = self.page.locator(f"ul.ui-autocomplete li a:has-text('{search_text}')").first
        try:
            option.wait_for(state="visible", timeout=2500)
            option.click()
        except Exception:
            first_el.press("Enter")

    def is_visible(self, locator: Union[Locator, str], timeout_ms: int = 5000) -> bool:
        """Checks if an element is visible on the page within timeout."""
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        try:
            expect(target.first).to_be_visible(timeout=timeout_ms)
            return True
        except Exception:
            return False

    def get_text(self, locator: Union[Locator, str]) -> str:
        """Returns the trimmed text content of an element."""
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        return target.first.inner_text().strip()

    def wait_for_ready(self) -> None:
        """Waits for the DOM and network state to settle."""
        self.page.wait_for_load_state("domcontentloaded")

    def take_screenshot(self, name: str) -> bytes:
        """Captures a screenshot of the current page."""
        self.logger.info(f"Capturing screenshot: {name}")
        return self.page.screenshot(path=f"test-results/{name}.png", full_page=True)
