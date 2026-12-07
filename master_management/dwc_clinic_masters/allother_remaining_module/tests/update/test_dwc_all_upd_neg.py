"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (UPDATE Negative Operations).
Validates TC-NEG-DWC-UPD-01 through TC-NEG-DWC-UPD-04 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_update_page import DwcAllUpdatePage
except ImportError:
    from ...pages.dwc_all_update_page import DwcAllUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcAllUpdatePage:
    """Provides an authenticated DwcAllUpdatePage session on /masters with DWC active."""
    up = DwcAllUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.negative
class TestDwcAllUpdNeg:
    """Negative test suite for DWC All Other Remaining Modules Update operations (4 Test Cases)."""

    def test_tc_neg_dwc_upd_01_clear_mandatory_field(self, update_page: DwcAllUpdatePage):
        """TC-NEG-DWC-UPD-01: Clear Mandatory Field During Edit in DWC Sub-Module."""
        update_page.execute_upd_neg_01_clear_mandatory_field("TC-NEG-DWC-UPD-01")

    def test_tc_neg_dwc_upd_02_clear_required_mapping(self, update_page: DwcAllUpdatePage):
        """TC-NEG-DWC-UPD-02: Clear Required Selection or Mapping During Edit."""
        update_page.execute_upd_neg_02_clear_required_mapping("TC-NEG-DWC-UPD-02")

    def test_tc_neg_dwc_upd_03_cancel_edit_discards(self, update_page: DwcAllUpdatePage):
        """TC-NEG-DWC-UPD-03: Cancel Edit Modal Discards Changes."""
        update_page.execute_upd_neg_03_cancel_edit_discards("TC-NEG-DWC-UPD-03")

    def test_tc_neg_dwc_upd_04_whitespace_input(self, update_page: DwcAllUpdatePage):
        """TC-NEG-DWC-UPD-04: Save Invalid/Malformed Input During Edit."""
        update_page.execute_upd_neg_04_whitespace_input("TC-NEG-DWC-UPD-04")
