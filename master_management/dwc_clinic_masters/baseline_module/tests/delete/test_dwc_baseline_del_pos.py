"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (DELETE Positive Operations).
Validates TC-DEL-POS-MASTER-DWC-01 to TC-DEL-POS-MASTER-DWC-11 (11 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_delete_page import DwcBaselineMasterDeletePage
except ImportError:
    from ...pages.dwc_delete_page import DwcBaselineMasterDeletePage


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcBaselineMasterDeletePage:
    """Provides an authenticated DwcBaselineMasterDeletePage session on /masters."""
    dp = DwcBaselineMasterDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.delete
@pytest.mark.positive
@pytest.mark.baseline
class TestDwcBaselineDelPos:
    """Positive test cases for DWC Baseline Master Delete operations (11 Test Cases)."""

    def test_tc_del_pos_master_dwc_01_confirm_dialog(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-01: Verify Delete confirmation dialog appears (Disease Type)."""
        delete_page.verify_delete_dialog_visible("TC-DEL-POS-MASTER-DWC-01")

    def test_tc_del_pos_master_dwc_02_delete_active_record(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-02: Delete an Active record (Disease Type)."""
        delete_page.execute_delete_active_record("TC-DEL-POS-MASTER-DWC-02")

    def test_tc_del_pos_master_dwc_03_delete_inactive_record(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-03: Delete an Inactive record (Agni Vikriti)."""
        delete_page.execute_delete_inactive_record("TC-DEL-POS-MASTER-DWC-03")

    def test_tc_del_pos_master_dwc_04_delete_child_record(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-04: Delete a child record (Disease Subtype)."""
        delete_page.execute_delete_child_record("TC-DEL-POS-MASTER-DWC-04")

    def test_tc_del_pos_master_dwc_05_filtered_delete(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-05: Delete while Search filter is active (Allergy Type)."""
        delete_page.execute_delete_filtered("TC-DEL-POS-MASTER-DWC-05")

    def test_tc_del_pos_master_dwc_06_page2_delete(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-06: Delete record on Page 2 (Medicine Generic)."""
        delete_page.execute_delete_page2("TC-DEL-POS-MASTER-DWC-06")

    def test_tc_del_pos_master_dwc_07_refresh_persistence(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-07: Persistence of Deletion After Browser Refresh (Occupation)."""
        delete_page.execute_delete_refresh_persistence("TC-DEL-POS-MASTER-DWC-07")

    def test_tc_del_pos_master_dwc_08_history_modal(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-08: History modal reflects deletion (Family History)."""
        delete_page.execute_delete_history("TC-DEL-POS-MASTER-DWC-08")

    def test_tc_del_pos_master_dwc_09_comorbidity_delete(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-09: Delete Comorbidity record."""
        delete_page.execute_delete_comorbidity("TC-DEL-POS-MASTER-DWC-09")

    def test_tc_del_pos_master_dwc_10_multiple_delete(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-10: Delete records across masters (Marital Status & Prakriti)."""
        delete_page.execute_delete_multiple("TC-DEL-POS-MASTER-DWC-10")

    def test_tc_del_pos_master_dwc_11_state_reset(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-POS-MASTER-DWC-11: State reset switching masters after cancelling delete."""
        delete_page.execute_delete_state_reset("TC-DEL-POS-MASTER-DWC-11")
