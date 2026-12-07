"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (CREATE Negative Operations).
Validates TC-NEG-DWC-CREATE-01 through TC-NEG-DWC-CREATE-04 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage
except ImportError:
    from ...pages.dwc_all_master_page import DwcAllMasterPage


@pytest.fixture
def dwc_all_page(authenticated_page: Page) -> DwcAllMasterPage:
    """Provides an authenticated DwcAllMasterPage session on /masters with DWC active."""
    page_obj = DwcAllMasterPage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.create
@pytest.mark.negative
class TestDwcAllCreateNeg:
    """Negative test cases for DWC All Other Remaining Modules Create operations (4 Test Cases)."""

    def test_tc_neg_dwc_create_01_empty_mandatory_field(self, dwc_all_page: DwcAllMasterPage):
        """TC-NEG-DWC-CREATE-01: Submit Add Record with Empty or Whitespace Mandatory Field."""
        dwc_all_page.execute_create_neg_01_empty_mandatory_field("TC-NEG-DWC-CREATE-01")

    def test_tc_neg_dwc_create_02_missing_required_selection(self, dwc_all_page: DwcAllMasterPage):
        """TC-NEG-DWC-CREATE-02: Submit Mapping or Template Record Missing Required Selection or Field."""
        dwc_all_page.execute_create_neg_02_missing_required_selection("TC-NEG-DWC-CREATE-02")

    def test_tc_neg_dwc_create_03_duplicate_entry(self, dwc_all_page: DwcAllMasterPage):
        """TC-NEG-DWC-CREATE-03: Submit Duplicate Entry in a DWC Master Sub-Module."""
        dwc_all_page.execute_create_neg_03_duplicate_entry("TC-NEG-DWC-CREATE-03")

    def test_tc_neg_dwc_create_04_cancel_discards_input(self, dwc_all_page: DwcAllMasterPage):
        """TC-NEG-DWC-CREATE-04: Cancel Add Record Modal Discards Unsaved Input."""
        dwc_all_page.execute_create_neg_04_cancel_discards_input("TC-NEG-DWC-CREATE-04")
