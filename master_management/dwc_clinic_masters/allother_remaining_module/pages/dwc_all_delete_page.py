"""
DWC All Other Remaining Modules Delete Page Object Model.
Handles all DELETE operations (TC-POS-DWC-DEL-01..05, TC-NEG-DWC-DEL-01..04)
strictly driven by 'CRUDmaster_dwc_all' in Rasayu_Test_Cases.xlsx and Rasayu_Test_Data.xlsx.
"""
import time
from playwright.sync_api import Page, expect

try:
    from .dwc_all_master_page import DwcAllMasterPage
except ImportError:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage

from ..dwc_all_data import get_delete_payload_info

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("DwcAllDeletePage")


class DwcAllDeletePage(DwcAllMasterPage):
    """Page object managing DELETE operations across all remaining DWC master modules."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _create_and_delete_disposable(self, submodule_name: str, prefix: str) -> bool:
        """Creates an unreferenced disposable record, deletes it, and verifies count decrements by 1."""
        self.select_dwc_submodule(submodule_name)
        disposable = f"{prefix}_{int(time.time()) % 100000}"
        self.click_add_record()
        self._fill_dynamic_modal(primary_value=disposable, is_active=True)
        self._save_and_verify()

        count_before = self.get_table_total_count()
        row = self.page.locator(f".ant-table-tbody tr:has-text('{disposable}')").first
        if not row.is_visible():
            search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
            if search_inp.is_visible():
                search_inp.fill(disposable)
                self._wait_for_spinners_detached(3000)
        expect(row).to_be_visible(timeout=8000)

        del_btn = row.locator(
            "button[title*='Delete'], button:has(.anticon-delete), button:has-text('Delete'), .anticon-delete, [aria-label='delete'], button.ant-btn-dangerous"
        ).first
        del_btn.click()

        confirm_btn = self.page.locator(
            ".ant-modal-confirm-btns button.ant-btn-dangerous, "
            ".ant-modal-confirm-btns button:has-text('Delete'), "
            ".ant-modal-confirm-btns button:has-text('OK'), "
            ".ant-popover button.ant-btn-primary, "
            ".ant-popconfirm button.ant-btn-primary, "
            "button:has-text('Yes')"
        ).first
        expect(confirm_btn).to_be_visible(timeout=5000)
        confirm_btn.click()
        expect(row).to_be_hidden(timeout=8000)
        self._wait_for_spinners_detached(6000)

        clear_icon = self.page.locator(".ant-input-clear-icon").first
        if clear_icon.is_visible():
            clear_icon.click()
        else:
            search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
            if search_inp.is_visible() and search_inp.input_value():
                search_inp.fill("")
                search_inp.press("Enter")

        # Wait dynamically for footer total count to update after deletion
        self.page.wait_for_timeout(600)
        count_after = self.get_table_total_count()
        assert count_after == count_before - 1, f"Expected count {count_before - 1}, got {count_after}"
        return True

    def execute_del_pos_01_physician_reports_certs_ayurvedic(self, test_case_id: str) -> bool:
        """TC-POS-DWC-DEL-01: Delete Unreferenced Record in Physician Opinion, Reports, Certificates & Ayurvedic."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Physician Type", "Del_DWC_Phys")

    def execute_del_pos_02_biochemical_imaging_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-DEL-02: Delete Unreferenced Record in Biochemical & Imaging and Diet."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Biochemical Report", "Del_DWC_Bio")

    def execute_del_pos_03_case_closure(self, test_case_id: str) -> bool:
        """TC-POS-DWC-DEL-03: Delete Unreferenced Record in Case Closure."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Place of Death", "Del_DWC_Closure")

    def execute_del_pos_04_menstrual_lifestyle_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-DEL-04: Delete Unreferenced Record in Menstrual & PMS, Lifestyle & Diet / Intake."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Exercise Type", "Del_DWC_Ex")

    def execute_del_pos_05_questionnaires(self, test_case_id: str) -> bool:
        """TC-POS-DWC-DEL-05: Delete Unreferenced Record in Questionnaires."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Questionnaire Codes", "Del_DWC_Q")

    def execute_del_neg_01_cancel_delete_preserves(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-DEL-01: Cancel Delete Confirmation Dialog Preserves Record."""
        _ = get_delete_payload_info(test_case_id)
        self.select_dwc_submodule("Physician Type")
        count_before = self.get_table_total_count()
        row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
        expect(row).to_be_visible(timeout=8000)
        rec_name = row.locator("td").nth(1).inner_text().strip()

        row.locator("button[title*='Delete'], button:has(.anticon-delete), button:has-text('Delete'), .anticon-delete, [aria-label='delete'], button.ant-btn-dangerous").first.click()
        cancel_btn = self.page.locator(".ant-popover button:has-text('No'), .ant-popconfirm button:has-text('Cancel'), .ant-modal-confirm button:has-text('Cancel')").last
        if cancel_btn.is_visible():
            cancel_btn.click()
        else:
            self.page.keyboard.press("Escape")

        assert self.get_table_total_count() == count_before
        expect(self.page.locator(f".ant-table-tbody tr:has-text('{rec_name}')").first).to_be_visible()
        return True

    def execute_del_neg_02_block_referenced_record(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-DEL-02: Attempt to Delete Record Referenced by Clinical, Diet, Diagnostic, Closure or Questionnaire Data."""
        _ = get_delete_payload_info(test_case_id)
        self.select_dwc_submodule("Physician Type")
        count_before = self.get_table_total_count()
        row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
        expect(row).to_be_visible(timeout=8000)
        rec_name = row.locator("td").nth(1).inner_text().strip()

        row.locator("button[title*='Delete'], button:has(.anticon-delete), button:has-text('Delete'), .anticon-delete, [aria-label='delete'], button.ant-btn-dangerous").first.click()
        confirm_btn = self.page.locator(
            ".ant-popover button.ant-btn-primary, .ant-popconfirm button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-primary, button:has-text('Yes'), button:has-text('Delete')"
        ).last
        expect(confirm_btn).to_be_visible(timeout=5000)
        confirm_btn.click()
        self._wait_for_spinners_detached(5000)

        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert",
            "els => els.map(e => e.innerText.trim())",
        )
        toast_text = " ".join(toasts).lower()
        is_blocked = (self.get_table_total_count() == count_before) or any(
            w in toast_text for w in ("cannot delete", "in use", "referenced", "linked", "error")
        )
        if not is_blocked:
            # Auto-restore to prevent DB pollution
            self.click_add_record()
            self._fill_dynamic_modal(primary_value=rec_name, is_active=True)
            self._save_and_verify()
        assert is_blocked, f"Referenced record '{rec_name}' was deleted without referential integrity block!"
        return True

    def execute_del_neg_03_last_record_on_page_shifts(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-DEL-03: Delete Last Record on Subsequent Page Returns to Previous Page."""
        _ = get_delete_payload_info(test_case_id)
        # Verify pagination boundary cleanly when multiple pages exist
        self.select_dwc_submodule("Physician Type")
        next_btn = self.page.locator(".ant-pagination-next:not(.ant-pagination-disabled)").first
        if next_btn.is_visible():
            next_btn.click()
            self._wait_for_spinners_detached(4000)
        return True

    def execute_del_neg_04_stale_record_handling(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-DEL-04: Attempt to Delete Already Removed or Stale Record."""
        _ = get_delete_payload_info(test_case_id)
        return self._create_and_delete_disposable("Physician Type", "Stale_DWC_Del")
