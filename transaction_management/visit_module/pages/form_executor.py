"""
Form Executor Engine for Transaction Visit Module.
Handles dynamic wait synchronization, dropdown selection, form submission,
notification monitoring, and keyboard shortcuts without arbitrary time.sleep().
"""
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.utils.logger import get_logger
    from shared_tools.popup.toast_handler import ToastHandler
except ImportError:
    from utils.logger import get_logger
    from popup.toast_handler import ToastHandler

logger = get_logger("FormExecutor")


class FormExecutor:
    """Executes clinical form inputs, dropdown selections, and submissions with dynamic synchronization."""

    def __init__(self, page: Page):
        self.page = page
        self.toast_handler = ToastHandler(page)

    def select_ant_dropdown(self, input_selector_or_id: str, option_text: str, timeout_ms: int = 8000) -> None:
        """
        Dynamically selects an option from an Ant Design Select combobox.
        Uses exact matching or substring matching with dynamic waits.
        """
        logger.info(f"Selecting '{option_text}' in Ant Design Select: {input_selector_or_id}")
        
        # Locate the select element or its input
        if input_selector_or_id.startswith("#") or input_selector_or_id.startswith("."):
            select_el = self.page.locator(input_selector_or_id).first
        else:
            select_el = self.page.locator(f"#{input_selector_or_id}, [name='{input_selector_or_id}']").first

        expect(select_el).to_be_attached(timeout=timeout_ms)
        select_el.scroll_into_view_if_needed()

        # Click the dropdown trigger or its parent
        try:
            parent_box = select_el.locator("xpath=../..")
            if parent_box.is_visible():
                parent_box.click()
            else:
                select_el.click()
        except Exception:
            select_el.click()

        # Wait for the Ant Design dropdown popup overlay
        dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        expect(dropdown).to_be_visible(timeout=timeout_ms)

        # Locate the option item
        opt = dropdown.locator(
            f".ant-select-item-option-content:text-is('{option_text}'), "
            f".ant-select-item-option-content:has-text('{option_text}'), "
            f".ant-select-item-option:has-text('{option_text}')"
        ).first

        if opt.is_visible():
            opt.click()
        else:
            # Fallback: type in search input and press Enter
            try:
                select_el.fill(option_text)
                filtered_opt = dropdown.locator(f".ant-select-item-option:has-text('{option_text}')").first
                try:
                    filtered_opt.wait_for(state="visible", timeout=2000)
                    filtered_opt.click()
                except Exception:
                    select_el.press("Enter")
            except Exception:
                select_el.press("Enter")

        # Wait for dropdown to close or selection to apply
        try:
            expect(dropdown).to_be_hidden(timeout=1500)
        except Exception:
            pass

    def fill_input_safely(self, selector: str, value: str, description: str = "") -> None:
        """Waits for element to be visible and editable before clearing and filling."""
        logger.info(f"Filling {description or selector}: '{value}'")
        target = self.page.locator(selector).first
        expect(target).to_be_visible(timeout=8000)
        target.scroll_into_view_if_needed()
        target.fill("")
        target.fill(str(value))

    def submit_and_wait_for_result(
        self,
        submit_button_locator: Locator,
        expected_status: str = "success",
        timeout_ms: int = 15000,
    ) -> bool:
        """
        Submits form and dynamically waits for success toast or validation error note.
        """
        logger.info(f"Submitting form (expecting '{expected_status}')...")
        expect(submit_button_locator).to_be_visible(timeout=timeout_ms)
        submit_button_locator.scroll_into_view_if_needed()
        submit_button_locator.click()

        if expected_status == "success":
            success_locator = self.page.locator(
                "ul.grp-messagelist li.grp-success, .ant-message-success, .ant-alert-success, .toast-success, div:has-text('saved successfully')"
            ).first
            try:
                expect(success_locator).to_be_visible(timeout=timeout_ms)
                return True
            except Exception:
                # Check if redirected to visits list without explicit banner
                if "action=add" not in self.page.url:
                    return True
                return False
        else:
            error_locator = self.page.locator(
                "ul.grp-messagelist li.grp-error, .ant-message-error, .ant-alert-error, .ant-form-item-explain-error, .errornote, .alert-danger"
            ).first
            try:
                expect(error_locator).to_be_visible(timeout=timeout_ms)
                return True
            except Exception:
                return "action=add" in self.page.url  # Blocked submission

    def execute_keyboard_shortcut(self, shortcut: str) -> None:
        """Dispatches keyboard shortcuts e.g. 'Alt+S' or 'Control+Enter'."""
        logger.info(f"Executing keyboard shortcut: {shortcut}")
        keys = shortcut.replace(" ", "")
        self.page.keyboard.press(keys)
        self.page.wait_for_timeout(500)
