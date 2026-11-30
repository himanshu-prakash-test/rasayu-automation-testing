"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (UPDATE Positive Operations).
Validates TC-UPD-POS-MASTER-DWC-01 to TC-UPD-POS-MASTER-DWC-15 (15 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_update_page import DwcBaselineMasterUpdatePage
except ImportError:
    from ...pages.dwc_update_page import DwcBaselineMasterUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcBaselineMasterUpdatePage:
    """Provides an authenticated DwcBaselineMasterUpdatePage session on /masters."""
    up = DwcBaselineMasterUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.positive
@pytest.mark.baseline
class TestDwcBaselineUpdPos:
    """Positive test cases for DWC Baseline Master Update operations (15 Test Cases)."""

    def test_tc_upd_pos_master_dwc_01_edit_modal_prepopulated(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-01: Verify Edit modal pre-populates existing data."""
        update_page.verify_edit_modal_prepopulated("TC-UPD-POS-MASTER-DWC-01")

    def test_tc_upd_pos_master_dwc_02_mandatory_name_and_description(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-02: Update mandatory field only / Name & Description (Disease Type)."""
        update_page.execute_name_and_desc_update("TC-UPD-POS-MASTER-DWC-02")

    def test_tc_upd_pos_master_dwc_03_clear_description(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-03: Update or clear optional Description field (Comorbidity)."""
        update_page.execute_description_clear("TC-UPD-POS-MASTER-DWC-03")

    def test_tc_upd_pos_master_dwc_04_dependent_parent_and_name(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-04: Update parent dropdown and/or name (Disease Subtype)."""
        update_page.execute_dependent_master_update("TC-UPD-POS-MASTER-DWC-04")

    def test_tc_upd_pos_master_dwc_05_status_toggle(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-05: Toggle Status (Inactive -> Active -> Inactive) (Agni Vikriti)."""
        update_page.execute_status_toggle_update("TC-UPD-POS-MASTER-DWC-05")

    def test_tc_upd_pos_master_dwc_06_name_only_allergy_type(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-06: Update name on Allergy Type."""
        update_page.execute_name_only_update("TC-UPD-POS-MASTER-DWC-06")

    def test_tc_upd_pos_master_dwc_07_keyboard_shortcut_alt_s(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-07: Save update using keyboard shortcut Alt + S (Prakriti)."""
        update_page.execute_shortcut_update("TC-UPD-POS-MASTER-DWC-07")

    def test_tc_upd_pos_master_dwc_08_filtered_update(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-08: Update while Search filter is active (Disease Type)."""
        update_page.execute_filtered_update("TC-UPD-POS-MASTER-DWC-08")

    def test_tc_upd_pos_master_dwc_09_page2_update(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-09: Update a record on Page 2 (Medicine Generic)."""
        update_page.execute_page2_update("TC-UPD-POS-MASTER-DWC-09")

    def test_tc_upd_pos_master_dwc_10_refresh_persistence(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-10: UI persistence after browser refresh F5 (Occupation)."""
        update_page.execute_refresh_persistence("TC-UPD-POS-MASTER-DWC-10")

    def test_tc_upd_pos_master_dwc_11_history_modal_audit(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-11: History modal reflects the update (Family History)."""
        update_page.execute_history_modal_update("TC-UPD-POS-MASTER-DWC-11")

    def test_tc_upd_pos_master_dwc_12_clean_modal_switching(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-12: Clean modal state when switching masters after update."""
        update_page.execute_clean_modal_switching("TC-UPD-POS-MASTER-DWC-12")

    def test_tc_upd_pos_master_dwc_13_save_without_modification(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-13: Open Edit modal and save without modifying any fields (Marital Status)."""
        update_page.execute_save_without_modification("TC-UPD-POS-MASTER-DWC-13")

    def test_tc_upd_pos_master_dwc_14_whitespace_trimmed(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-14: Whitespace trimming on name update (Prakriti)."""
        update_page.execute_whitespace_trimmed_update("TC-UPD-POS-MASTER-DWC-14")

    def test_tc_upd_pos_master_dwc_15_comorbidity_rename(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-POS-MASTER-DWC-15: Update Comorbidity Name to Peripheral Neuropathy."""
        update_page.execute_comorbidity_rename("TC-UPD-POS-MASTER-DWC-15")
