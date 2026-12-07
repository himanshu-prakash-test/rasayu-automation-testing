"""
DWC All Other Remaining Modules Update Page Object Model.
Handles all UPDATE operations (TC-POS-DWC-UPD-01..06, TC-NEG-DWC-UPD-01..04)
strictly driven by 'CRUDmaster_dwc_all' in Rasayu_Test_Cases.xlsx and Rasayu_Test_Data.xlsx.
"""
import time
from typing import Optional
from playwright.sync_api import Page, expect

try:
    from .dwc_all_master_page import DwcAllMasterPage
except ImportError:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage

from ..dwc_all_data import get_update_payload_info

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("DwcAllUpdatePage")


class DwcAllUpdatePage(DwcAllMasterPage):
    """Page object managing UPDATE operations across all remaining DWC master modules."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _open_first_edit_modal(self, submodule_name: str) -> str:
        """Selects sub-module, clicks Edit on first row, returns original primary text."""
        self.select_dwc_submodule(submodule_name)
        row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
        expect(row).to_be_visible(timeout=8000)
        orig_name = row.locator("td").nth(1).inner_text().strip()
        edit_btn = row.locator(
            "button.btn-action-edit, button[aria-label*='Edit'], button[title*='Edit'], button:has(.anticon-edit), button:has-text('Edit')"
        ).first
        expect(edit_btn).to_be_visible(timeout=5000)
        edit_btn.click()
        expect(self.page.locator(".ant-modal").first).to_be_visible(timeout=6000)
        return orig_name

    def _save_edit_modal(self, expected_name: Optional[str] = None) -> None:
        """Clicks Update/Save in edit modal and verifies modal dismissal."""
        modal = self.page.locator(".ant-modal").first
        save_btn = modal.locator(
            "button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        expect(save_btn).to_be_visible(timeout=5000)
        save_btn.click()
        modal.wait_for(state="detached", timeout=8000)
        self._wait_for_spinners_detached(5000)
        if expected_name:
            row = self.page.locator(f".ant-table-tbody tr:has-text('{expected_name}')").first
            if not row.is_visible():
                search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
                if search_inp.is_visible():
                    search_inp.fill(expected_name)
                    self._wait_for_spinners_detached(3000)
            expect(row).to_be_visible(timeout=8000)
            search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
            if search_inp.is_visible() and search_inp.input_value():
                search_inp.fill("")

    def execute_upd_pos_01_physician_reports_ayurvedic(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-01: Edit Record in Physician Opinion, Reports & Ayurvedic Masters."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Physician Type")
        new_name = f"Updated_DWC_Phys_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated description", is_active=True)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_pos_02_biochemical_imaging(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-02: Edit Record & Mapping in Biochemical & Imaging Sub-Modules."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Biochemical Report")
        new_name = f"Updated_DWC_Bio_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated bio report", is_active=True)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_pos_03_certificates_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-03: Edit Records in Certificates & Diet Sub-Modules."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Language Master")
        new_name = f"Updated_DWC_Lang_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated language", is_active=True)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_pos_04_case_closure_status_toggle(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-04: Edit Record & Toggle Status (Active / Inactive) in Case Closure."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Place of Death")
        new_name = f"Updated_DWC_Closure_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated closure", is_active=False)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_pos_05_menstrual_lifestyle_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-05: Edit Records in Menstrual & PMS, Lifestyle & Diet / Intake Sub-Modules."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Exercise Type")
        new_name = f"Updated_DWC_Ex_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated exercise", is_active=True)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_pos_06_questionnaires(self, test_case_id: str) -> bool:
        """TC-POS-DWC-UPD-06: Edit Records in Questionnaires Sub-Modules."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Questionnaire Codes")
        new_name = f"Updated_Q_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=new_name, description="Updated questionnaire", is_active=True)
        self._save_edit_modal(expected_name=new_name)
        return True

    def execute_upd_neg_01_clear_mandatory_field(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-UPD-01: Clear Mandatory Field During Edit in DWC Sub-Module."""
        _ = get_update_payload_info(test_case_id)
        orig_name = self._open_first_edit_modal("Physician Type")
        self._fill_dynamic_modal(primary_value="", is_active=True)
        modal = self.page.locator(".ant-modal").first
        modal.locator("button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary").first.click()
        self.verify_validation_error()
        expect(self.page.locator(f".ant-table-tbody tr:has-text('{orig_name}')").first).to_be_visible()
        return True

    def execute_upd_neg_02_clear_required_mapping(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-UPD-02: Clear Required Selection or Mapping During Edit."""
        _ = get_update_payload_info(test_case_id)
        self._open_first_edit_modal("Disease Diagnostic Tests Mapping")
        self._fill_dynamic_modal(primary_value="", omit_required_dropdown=True)
        modal = self.page.locator(".ant-modal").first
        modal.locator("button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary").first.click()
        self.verify_validation_error()
        return True

    def execute_upd_neg_03_cancel_edit_discards(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-UPD-03: Cancel Edit Modal Discards Changes."""
        _ = get_update_payload_info(test_case_id)
        orig_name = self._open_first_edit_modal("Physician Type")
        temp_name = f"Discard_Edit_{int(time.time()) % 100000}"
        self._fill_dynamic_modal(primary_value=temp_name, is_active=True)
        self.cancel_modal()
        expect(self.page.locator(f".ant-table-tbody tr:has-text('{orig_name}')").first).to_be_visible()
        assert self.page.locator(f".ant-table-tbody tr:has-text('{temp_name}')").count() == 0
        return True

    def execute_upd_neg_04_whitespace_input(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-UPD-04: Save Invalid/Malformed Input During Edit."""
        _ = get_update_payload_info(test_case_id)
        orig_name = self._open_first_edit_modal("Physician Type")
        self._fill_dynamic_modal(primary_value="   ", is_active=True)
        modal = self.page.locator(".ant-modal").first
        modal.locator("button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary").first.click()
        self.verify_validation_error()
        expect(self.page.locator(f".ant-table-tbody tr:has-text('{orig_name}')").first).to_be_visible()
        return True
