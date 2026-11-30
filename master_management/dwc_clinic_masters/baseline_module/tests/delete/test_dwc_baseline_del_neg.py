"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (DELETE Negative Operations).
Validates TC-DEL-NEG-MASTER-DWC-01 to TC-DEL-NEG-MASTER-DWC-05 (5 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page, expect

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
@pytest.mark.negative
@pytest.mark.baseline
class TestDwcBaselineDelNeg:
    """Negative test cases for DWC Baseline Master Delete operations (Zero Hardcoded Data)."""

    def test_tc_del_neg_master_dwc_01_cancel_deletion_modal(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-NEG-MASTER-DWC-01: Cancel Deletion via Cancel Button, Close Icon (X), or Esc Key."""
        delete_page.execute_negative_cancel_delete("TC-DEL-NEG-MASTER-DWC-01")

    def test_tc_del_neg_master_dwc_02_delete_parent_with_active_children(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-NEG-MASTER-DWC-02: Attempt Deletion of Parent Record with Active Child Records."""
        delete_page.execute_negative_delete_cascade_block("TC-DEL-NEG-MASTER-DWC-02")

    def test_tc_del_neg_master_dwc_03_delete_parent_with_inactive_children(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-NEG-MASTER-DWC-03: Attempt Deletion of Parent Record Linked to Inactive Child Records."""
        delete_page.execute_negative_delete_referential_integrity("TC-DEL-NEG-MASTER-DWC-03")

    def test_tc_del_neg_master_dwc_04_double_click_debounce(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-NEG-MASTER-DWC-04: Rapid Double-Click on Confirm Delete Button."""
        delete_page.execute_negative_double_click_delete("TC-DEL-NEG-MASTER-DWC-04")

    def test_tc_del_neg_master_dwc_05_clinic_isolation(self, delete_page: DwcBaselineMasterDeletePage):
        """TC-DEL-NEG-MASTER-DWC-05: Verify DWC Delete cannot delete RAC-scoped master records."""
        delete_page.execute_negative_clinic_isolation("TC-DEL-NEG-MASTER-DWC-05")
