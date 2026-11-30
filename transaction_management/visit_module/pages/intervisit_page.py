"""
Intervisit Sub-tab Page Object.
Handles filling, updating, reading, and saving Intervisit records.
"""
from typing import Dict, Any, Optional
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.base.base_page import BasePage
    from shared_tools.utils.logger import get_logger
except ImportError:
    from base.base_page import BasePage
    from utils.logger import get_logger

from .form_executor import FormExecutor

logger = get_logger("IntervisitPage")


class IntervisitPage(BasePage):
    """Page actions and locators for the Intervisit sub-tab form."""

    def __init__(self, page: Page):
        super().__init__(page, context_name="IntervisitPage")
        self.executor = FormExecutor(page)

    @property
    def intervisit_tab_button(self) -> Locator:
        return self.page.locator(
            "button:has-text('Intervisit'), .ant-tabs-tab:has-text('Intervisit'), a:has-text('Intervisit')"
        ).first

    @property
    def save_button(self) -> Locator:
        return self.page.locator("button:has-text('Save intervisit'), button:has-text('Save')").first

    @property
    def cancel_button(self) -> Locator:
        return self.page.locator("button:has-text('Cancel')").first

    @property
    def back_to_visits_button(self) -> Locator:
        return self.page.locator("button:has-text('Back to Visits'), a:has-text('Back to Visits')").first

    @property
    def visit_date_input(self) -> Locator:
        return self.page.locator("#visit_date, input[placeholder*='YYYY-MM-DD'], .ant-picker input").first

    @property
    def notes_textarea(self) -> Locator:
        return self.page.locator(
            "#intervisit_reason_sr_physician_comment, textarea[placeholder*='comment'], textarea[name*='comment'], textarea"
        ).first

    @property
    def reason_dropdown(self) -> Locator:
        return self.page.locator(".ant-select:has(#reason_id), #reason_id, .ant-select:has-text('Reason')").first

    def open_subtab(self) -> None:
        """Clicks the Intervisit subtab button."""
        logger.info("Switching to Intervisit sub-tab...")
        if self.intervisit_tab_button.is_visible():
            self.intervisit_tab_button.click()
            self.page.wait_for_timeout(600)

    def fill_intervisit(self, data: Dict[str, Any]) -> None:
        """Fills Intervisit form fields: Date, Mode, Physician, Follow-up By, Reason, Notes."""
        logger.info(f"Filling Intervisit data: {data}")

        # Date
        iv_date = data.get("Date") or data.get("Visit Date")
        if iv_date and self.visit_date_input.is_visible():
            self.visit_date_input.fill("")
            self.visit_date_input.fill(str(iv_date))

        # Mode of Consultation
        mode = data.get("Mode/Contact Type") or data.get("Mode") or data.get("Mode of Consultation")
        if mode:
            try:
                self.executor.select_ant_dropdown("mode_of_consultation_id", str(mode))
            except Exception as e:
                logger.warning(f"Could not select Intervisit mode '{mode}': {e}")

        # Consulted By
        physician = data.get("Physician") or data.get("Consulted By")
        if physician:
            try:
                self.executor.select_ant_dropdown("consulted_by", str(physician))
            except Exception as e:
                logger.warning(f"Could not select Intervisit physician '{physician}': {e}")

        # Follow-up By
        follow_up = data.get("Follow-up By") or data.get("Follow Up By")
        if follow_up:
            try:
                self.executor.select_ant_dropdown("follow_up_by", str(follow_up))
            except Exception as e:
                logger.warning(f"Could not select Follow-up By '{follow_up}': {e}")

        # Reason
        reason = data.get("Reason")
        if reason:
            try:
                self.executor.select_ant_dropdown("reason_id", str(reason))
            except Exception as e:
                logger.warning(f"Could not select Intervisit reason '{reason}': {e}")

        # Sr. Physician Comment / Notes
        notes = (
            data.get("Sr. Physician Comment")
            or data.get("Clinical Notes/Observations")
            or data.get("Clinical Notes")
            or data.get("Observations")
            or data.get("Comment")
            or data.get("Notes")
        )
        if notes and self.notes_textarea.is_visible():
            self.notes_textarea.fill(str(notes))

    def save_intervisit(self) -> None:
        """Submits the Intervisit form."""
        logger.info("Saving Intervisit...")
        expect(self.save_button).to_be_visible(timeout=8000)
        self.save_button.click()
        self.page.wait_for_timeout(1000)

    def save_via_shortcut(self) -> None:
        """Saves Intervisit using Alt + S keyboard shortcut."""
        logger.info("Saving Intervisit via shortcut (Alt + S)...")
        self.page.keyboard.press("Alt+s")
        self.page.wait_for_timeout(1000)

    def cancel_intervisit(self) -> None:
        """Clicks Cancel on Intervisit form."""
        logger.info("Cancelling Intervisit...")
        if self.cancel_button.is_visible():
            self.cancel_button.click()
        elif self.back_to_visits_button.is_visible():
            self.back_to_visits_button.click()
        self.page.wait_for_timeout(600)

    def rapid_double_click_save(self) -> None:
        """Performs rapid double-click on Save intervisit button."""
        logger.info("Performing rapid double-click on Save intervisit...")
        if self.save_button.is_visible():
            self.save_button.dblclick()
            self.page.wait_for_timeout(800)

    def clear_visit_date(self) -> None:
        """Clears the mandatory Visit Date field."""
        logger.info("Clearing Visit Date...")
        if self.visit_date_input.is_visible():
            self.visit_date_input.click()
            self.page.keyboard.press("Meta+A")
            self.page.keyboard.press("Backspace")
            self.page.keyboard.press("Enter")
            self.page.wait_for_timeout(300)

    def verify_save_success(self) -> None:
        """Verifies success toast or return to visits list."""
        logger.info("Verifying Intervisit save success...")
        success = self.page.locator(
            "ul.grp-messagelist li.grp-success, .ant-message-success, .ant-alert-success, .toast-success, div:has-text('saved successfully'), div:has-text('Intervisit saved')"
        ).first
        try:
            expect(success).to_be_visible(timeout=8000)
        except Exception:
            expect(self.page).not_to_have_url(r".*action=add.*", timeout=5000)

    def verify_validation_error(self) -> None:
        """Verifies validation error highlights mandatory fields or prevents save."""
        logger.info("Verifying Intervisit validation error...")
        error_msg = self.page.locator(
            ".ant-form-item-explain-error, .ant-alert-error, .ant-message-error, .ant-form-item-has-error"
        ).first
        form_open = self.save_button.is_visible()
        success_toast = self.page.locator("ul.grp-messagelist li.grp-success, .ant-message-success").first
        assert not success_toast.is_visible(), "Form submitted invalid data and showed success message"
        assert error_msg.is_visible() or form_open, "Expected Intervisit form to block submission on invalid input"
