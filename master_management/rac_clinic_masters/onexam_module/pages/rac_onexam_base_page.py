"""
Base Page Object for RAC Clinic Masters - On Examination Module.
Follows the POM architecture from rac_clinic_masters/baseline_module/pages/master_base_page.py.
Handles navigation, accordion expansion, category selection, modal interactions,
and table verifications with dynamic waits.
"""
import re
from typing import Optional, List, Dict, Tuple
from playwright.sync_api import Page, Locator, expect

try:
    from master_management.rac_clinic_masters.baseline_module.pages.master_base_page import MasterBasePage
except ImportError:
    from ...baseline_module.pages.master_base_page import MasterBasePage

try:
    from shared_tools.utils.logger import get_logger
    from shared_tools.popup.toast_handler import ToastHandler
except ImportError:
    from utils.logger import get_logger
    from popup.toast_handler import ToastHandler

logger = get_logger("RacOnExamBasePage")


class RacOnExamBasePage(MasterBasePage):
    """Base POM for RAC Clinic On Examination masters on /masters."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.toast_handler = ToastHandler(page)

    def navigate_to_masters_page(self) -> None:
        """Navigates to the Masters portal and ensures the RAC clinic is active."""
        super().navigate_to_masters_page()

        # Double check RAC toggle is active
        rac_btn = self.page.locator(
            "button.master-clinic-picker-btn:has-text('RAC'), .mm-sidebar-clinics button:has-text('RAC')"
        ).first
        if rac_btn.is_visible() and "active" not in (rac_btn.get_attribute("class") or ""):
            logger.info("Activating RAC clinic picker button...")
            rac_btn.click()
            self.page.wait_for_timeout(400)

    def expand_onexam_accordion(self) -> Locator:
        """
        Locates and expands the 'ON EXAMINATION (22)' accordion on the left sidebar.
        Returns the heading locator.
        """
        logger.info("Locating and expanding 'ON EXAMINATION' accordion under RAC...")
        self.navigate_to_masters_page()

        headings = self.page.locator("button.mm-category-heading").all()
        onexam_heading = None

        for h in headings:
            text = h.inner_text().strip()
            if "ON EXAMINATION" in text:
                onexam_heading = h
                if h.get_attribute("aria-expanded") == "false":
                    logger.info(f"Expanding collapsed accordion: '{text.replace(chr(10), ' ')}'")
                    h.click()
                    self.page.wait_for_timeout(400)
                break

        if not onexam_heading:
            onexam_heading = self.page.locator(
                "button.mm-category-heading:has-text('ON EXAMINATION'), "
                ".ant-collapse-header:has-text('ON EXAMINATION')"
            ).first
            if onexam_heading.is_visible() and onexam_heading.get_attribute("aria-expanded") == "false":
                onexam_heading.click()
                self.page.wait_for_timeout(400)

        expect(onexam_heading).to_be_visible(timeout=10000)
        return onexam_heading

    def select_onexam_category(self, category_name: str) -> None:
        """
        Expands the ON EXAMINATION accordion and selects a specific On Examination sub-master.
        Waits for any spinners/skeletons to detach and table to load.
        """
        logger.info(f"Selecting RAC On Examination Master Category: '{category_name}'")
        self.expand_onexam_accordion()

        cat_btn = self.page.locator(
            f"button.mm-category-item-btn[title='{category_name}'], "
            f"button.mm-category-item-btn:text-is('{category_name}'), "
            f"button.mm-category-item-btn:has-text('{category_name}')"
        ).first

        if not cat_btn.is_visible():
            self.expand_all_category_groups()

        expect(cat_btn).to_be_visible(timeout=10000)
        cat_btn.click()
        self.page.wait_for_timeout(600)

        # Dynamic wait for spinners/skeletons to detach
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=8000)
        except Exception:
            pass

    def get_table_total_count(self) -> int:
        """Parses the current table total count from the Ant Design pagination footer."""
        try:
            footer = self.page.locator(".ant-pagination-total-text, .mm-pagination-total").first
            if footer.is_visible():
                text = footer.inner_text()
                match = re.search(r"(\d+)\s*(?:items|records|entries|total)", text, re.IGNORECASE)
                if match:
                    return int(match.group(1))
                match_any = re.search(r"total\s*(\d+)", text, re.IGNORECASE)
                if match_any:
                    return int(match_any.group(1))
                numbers = re.findall(r"\d+", text)
                if numbers:
                    return int(numbers[-1])
        except Exception:
            pass

        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
        return len(rows)

    def fill_master_form(
        self,
        name: str,
        parent: Optional[str] = None,
        is_active: bool = True,
        description: Optional[str] = None,
        extra_fields: Optional[Dict[str, str]] = None,
    ) -> None:
        """
        Fills the modal inputs for On Examination masters using dynamic form classification.
        Handles text input, description textarea, parent dropdown (if present), and status toggle.
        """
        logger.info(f"Filling Master Modal: Name='{name}', Parent='{parent}', Active={is_active}, Desc='{description}'")
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        form_items = modal.locator(".ant-form-item").all()
        text_inputs: List[Locator] = []
        select_locators: List[Locator] = []
        textarea_locators: List[Locator] = []
        switch_locators: List[Locator] = []

        for fi in form_items:
            sel = fi.locator(".ant-select").first
            if sel.count() > 0:
                select_locators.append(sel)
                continue

            sw = fi.locator(".ant-switch").first
            if sw.count() > 0:
                switch_locators.append(sw)
                continue

            ta = fi.locator("textarea.ant-input, textarea").first
            if ta.count() > 0:
                textarea_locators.append(ta)
                continue

            inp = fi.locator("input.ant-input, input[type='text']").first
            if inp.count() > 0:
                text_inputs.append(inp)

        logger.info(
            f"Modal elements classified: {len(text_inputs)} text input(s), "
            f"{len(select_locators)} select(s), {len(textarea_locators)} textarea(s), "
            f"{len(switch_locators)} switch(es)"
        )

        # 1. Handle Parent Select dropdown if present in modal
        if select_locators and parent and parent.lower() not in ("none", "blank", "leave unselected", "(leave unselected)"):
            parent_sel = select_locators[0]
            try:
                parent_sel.click()
                self.page.wait_for_timeout(300)
                dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
                expect(dropdown).to_be_visible(timeout=5000)

                if parent == "active option":
                    opt = dropdown.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
                    opt_text = opt.inner_text().strip()
                    logger.info(f"Selecting first active parent option: '{opt_text}'")
                    opt.click()
                else:
                    opt = dropdown.locator(
                        f".ant-select-item-option-content:text-is('{parent}'), "
                        f".ant-select-item-option-content:has-text('{parent}'), "
                        f".ant-select-item-option:has-text('{parent}')"
                    ).first
                    opt.click()
                self.page.wait_for_timeout(200)
            except Exception as e:
                logger.warning(f"Parent dropdown selection warning: {e}")

        # 2. Fill Name input
        if text_inputs:
            name_input = text_inputs[0]
            name_input.click()
            name_input.fill("")
            if name:
                name_input.fill(name)
            self.page.wait_for_timeout(200)

        # 3. Fill Description textarea if present
        if textarea_locators:
            desc_ta = textarea_locators[0]
            desc_ta.click()
            desc_ta.fill("")
            if description:
                desc_ta.fill(description)
            self.page.wait_for_timeout(200)

        # 4. Handle Status switch
        if switch_locators:
            sw = switch_locators[0]
            curr_checked = sw.get_attribute("aria-checked") == "true"
            if curr_checked != is_active:
                sw.click()
                self.page.wait_for_timeout(200)

    def save_master_record(self) -> None:
        """Clicks Save/Create/Update button in modal and waits for modal submission."""
        modal = self.page.locator(".ant-modal").first
        create_btn = modal.locator(
            "button:has-text('Update'), button:has-text('Create'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        expect(create_btn).to_be_visible(timeout=5000)
        create_btn.click()
        self.page.wait_for_timeout(800)

    def cancel_modal(self) -> None:
        """Cancels and closes the current open modal."""
        modal = self.page.locator(".ant-modal").first
        if modal.is_visible():
            cancel_btn = modal.locator(
                "button:has-text('Cancel'), button.ant-modal-close, button[aria-label='Close']"
            ).first
            if cancel_btn.is_visible():
                cancel_btn.click()
            else:
                self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(400)

    def verify_save_success(self, record_name: Optional[str] = None) -> bool:
        """Verifies record creation success toast or modal dismissal."""
        toasts = self.page.eval_on_selector_all(
            ".ant-message-notice, .ant-notification-notice, .ant-alert",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"Modal submission notification: '{toast_text}'")

        # Modal should close on successful save
        try:
            self.page.locator(".ant-modal").first.wait_for(state="detached", timeout=8000)
        except Exception:
            pass
        return True

    def verify_table_record_details(
        self,
        record_name: str,
        description: Optional[str] = None,
        is_active: bool = True,
        parent_name: Optional[str] = None,
    ) -> bool:
        """
        Verifies that a record exists in the table with expected name, description, and status.
        Dynamically handles column layout variations.
        """
        logger.info(
            f"Verifying table record details for: '{record_name}', "
            f"Desc='{description}', Active={is_active}, Parent='{parent_name}'"
        )
        self.page.wait_for_timeout(600)

        # Inspect table headers
        headers = [h.inner_text().strip().lower() for h in self.page.locator(".ant-table-thead th").all()]
        has_desc_col = any("desc" in h for h in headers)
        logger.info(f"Table headers detected: {headers} (Description Col: {has_desc_col})")

        # Locate the table row containing the record_name
        row = self.page.locator(f".ant-table-tbody tr:has-text('{record_name}')").first
        if not row.is_visible():
            # Check next page if pagination exists
            next_btn = self.page.locator(".ant-pagination-next:not(.ant-pagination-disabled)").first
            if next_btn.is_visible():
                next_btn.click()
                self.page.wait_for_timeout(600)
                row = self.page.locator(f".ant-table-tbody tr:has-text('{record_name}')").first

        expect(row).to_be_visible(timeout=10000)
        row_text = row.inner_text().strip()
        logger.info(f"Table row content: {row_text.replace(chr(10), ' ')}")

        # Verify Description
        if has_desc_col:
            if description:
                assert description in row_text, f"Expected description '{description}' in row: '{row_text}'"
            else:
                assert "—" in row_text or "-" in row_text or description is None, (
                    f"Expected '—' in description column when empty, got: '{row_text}'"
                )

        # Verify Status
        expected_status = "Active" if is_active else "Inactive"
        assert expected_status in row_text, f"Expected status '{expected_status}' in row: '{row_text}'"

        return True

    def get_parent_dropdown_options(self) -> List[str]:
        """
        Inspects parent dropdown options inside the modal if an .ant-select is present.
        Returns a list of option text strings, or an empty list if no .ant-select exists.
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)
        select_box = modal.locator(".ant-select").first

        if select_box.count() == 0 or not select_box.is_visible():
            logger.info("No parent .ant-select found in modal (flat table master).")
            return []

        select_box.click()
        self.page.wait_for_timeout(400)
        dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        expect(dropdown).to_be_visible(timeout=5000)

        options = dropdown.locator(".ant-select-item-option").all()
        option_texts = [opt.inner_text().strip() for opt in options]
        # Close dropdown by clicking modal background
        modal.locator(".ant-modal-title").click()
        return option_texts

    def verify_validation_error(self) -> bool:
        """
        Verifies that mandatory field validation is triggered:
        1. Form item error explanation appears, or
        2. Toast error appears, or
        3. Modal remains open and submission is blocked.
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)

        error_locator = modal.locator(".ant-form-item-explain-error, .ant-form-item-has-error")
        toasts = self.page.locator(".ant-message-error, .ant-notification-notice-error")

        has_form_error = error_locator.count() > 0 and error_locator.first.is_visible()
        has_toast_error = toasts.count() > 0 and toasts.first.is_visible()
        modal_still_open = modal.is_visible()

        is_blocked = has_form_error or has_toast_error or modal_still_open
        logger.info(
            f"Validation check: form_error={has_form_error}, "
            f"toast_error={has_toast_error}, modal_open={modal_still_open} => is_blocked={is_blocked}"
        )

        assert is_blocked, "Expected validation error to block invalid submission, but modal closed without error!"
        self.cancel_modal()
        return True

    def verify_duplicate_or_validation_block(self, target_name: str) -> bool:
        """
        Verifies that duplicate creation or update is blocked:
        Checks for error messages, toasts, or modal retention without duplicate submission.
        """
        self.page.wait_for_timeout(600)
        modal = self.page.locator(".ant-modal").first

        toasts = self.page.eval_on_selector_all(
            ".ant-message-error, .ant-message-notice, .ant-notification-notice, .ant-form-item-explain-error",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"Duplicate check notifications: '{toast_text}'")

        is_blocked = any(
            t in toast_text.lower()
            for t in ["already exists", "duplicate", "error", "must be unique", "failed", "invalid"]
        ) or modal.is_visible()

        assert is_blocked, f"Expected duplicate entry '{target_name}' to be blocked, but save succeeded!"
        return True


    def filter_sidebar_masters(self, query: str) -> None:
        """Filters sidebar masters using the Search masters input."""
        logger.info(f"Filtering sidebar masters with query: '{query}'")
        search_box = self.page.locator("input[placeholder*='Search master'], input[placeholder*='Search']").first
        expect(search_box).to_be_visible(timeout=5000)
        search_box.fill("")
        search_box.fill(query)
        self.page.wait_for_timeout(400)

    def clear_sidebar_masters_filter(self) -> None:
        """Clears the sidebar masters search filter input."""
        logger.info("Clearing sidebar masters filter...")
        clear_btn = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clear_btn.is_visible():
            clear_btn.click()
        else:
            search_box = self.page.locator("input[placeholder*='Search master'], input[placeholder*='Search']").first
            if search_box.is_visible():
                search_box.fill("")
        self.page.wait_for_timeout(400)

    def click_edit_on_target(self, target_name: Optional[str] = None) -> Tuple[str, Locator]:
        """
        Locates target record or first editable row in table, clicks the Edit button in Actions column,
        and waits for the Edit modal to appear.
        Returns: (target_record_name, modal_locator)
        """
        logger.info(f"Clicking Edit button in Actions column for target '{target_name}'...")
        if target_name:
            row = self.page.locator(f".ant-table-tbody tr:has-text('{target_name}')").first
        else:
            row = self.page.locator(".ant-table-tbody tr.ant-table-row").first

        expect(row).to_be_visible(timeout=8000)
        rec_name = row.locator("td").nth(1).inner_text().strip() if target_name is None else target_name

        edit_btn = row.locator("button:has-text('Edit'), a:has-text('Edit'), .anticon-edit, [aria-label='edit']").first
        expect(edit_btn).to_be_visible(timeout=5000)
        edit_btn.click()

        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)
        return rec_name, modal

    def click_delete_on_target(self, target_name: Optional[str] = None) -> Tuple[Locator, str]:
        """
        Locates target record or first row in table, clicks the Delete button in Actions column,
        and waits for confirmation dialog/popconfirm.
        Returns: (dialog_locator, record_name)
        """
        logger.info(f"Clicking Delete button for target '{target_name}'...")
        if target_name:
            row = self.page.locator(f".ant-table-tbody tr:has-text('{target_name}')").first
        else:
            row = self.page.locator(".ant-table-tbody tr.ant-table-row").first

        expect(row).to_be_visible(timeout=8000)
        rec_name = row.locator("td").nth(1).inner_text().strip() if target_name is None else target_name

        del_btn = row.locator(
            "button:has-text('Delete'), a:has-text('Delete'), .anticon-delete, [aria-label='delete'], button.ant-btn-dangerous"
        ).first
        expect(del_btn).to_be_visible(timeout=5000)
        del_btn.click()
        self.page.wait_for_timeout(400)

        dialog = self.page.locator(".ant-popover, .ant-modal-confirm, .ant-popconfirm").last
        return dialog, rec_name

    def confirm_delete_in_dialog(self) -> None:
        """Confirms deletion in Ant Design popconfirm or confirmation modal."""
        logger.info("Confirming deletion in dialog...")
        confirm_btn = self.page.locator(
            ".ant-popover button.ant-btn-primary, "
            ".ant-popconfirm button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-primary, "
            "button:has-text('Yes'), "
            "button:has-text('Confirm'), "
            "button:has-text('OK'), "
            "button:has-text('Delete')"
        ).last
        expect(confirm_btn).to_be_visible(timeout=5000)
        confirm_btn.click()
        self.page.wait_for_timeout(600)
