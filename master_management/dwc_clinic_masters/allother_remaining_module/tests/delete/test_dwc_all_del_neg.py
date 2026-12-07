"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (DELETE Negative Operations).
Validates TC-NEG-DWC-DEL-01 through TC-NEG-DWC-DEL-04 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_delete_page import DwcAllDeletePage
except ImportError:
    from ...pages.dwc_all_delete_page import DwcAllDeletePage


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcAllDeletePage:
    """Provides an authenticated DwcAllDeletePage session on /masters with DWC active."""
    dp = DwcAllDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.delete
@pytest.mark.negative
class TestDwcAllDelNeg:
    """Negative test suite for DWC All Other Remaining Modules Delete operations (4 Test Cases)."""

    def test_tc_neg_dwc_del_01_cancel_delete_preserves(self, delete_page: DwcAllDeletePage):
        """TC-NEG-DWC-DEL-01: Cancel Delete Confirmation Dialog Preserves Record."""
        delete_page.execute_del_neg_01_cancel_delete_preserves("TC-NEG-DWC-DEL-01")

    def test_tc_neg_dwc_del_02_block_referenced_record(self, delete_page: DwcAllDeletePage):
        """TC-NEG-DWC-DEL-02: Attempt to Delete Record Referenced by Clinical, Diet, Diagnostic, Closure or Questionnaire Data."""
        delete_page.execute_del_neg_02_block_referenced_record("TC-NEG-DWC-DEL-02")

    def test_tc_neg_dwc_del_03_last_record_on_page_shifts(self, delete_page: DwcAllDeletePage):
        """TC-NEG-DWC-DEL-03: Delete Last Record on Subsequent Page Returns to Previous Page."""
        delete_page.execute_del_neg_03_last_record_on_page_shifts("TC-NEG-DWC-DEL-03")

    def test_tc_neg_dwc_del_04_stale_record_handling(self, delete_page: DwcAllDeletePage):
        """TC-NEG-DWC-DEL-04: Attempt to Delete Already Removed or Stale Record."""
        delete_page.execute_del_neg_04_stale_record_handling("TC-NEG-DWC-DEL-04")
