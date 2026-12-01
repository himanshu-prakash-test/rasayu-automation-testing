"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (READ Positive Operations).
Validates TC-READ-POS-ONEXAM-DWC-01 to TC-READ-POS-ONEXAM-DWC-03 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_read_page import DwcOnExamReadPage
except ImportError:
    from ...pages.dwc_onexam_read_page import DwcOnExamReadPage


@pytest.fixture
def read_page(authenticated_page: Page) -> DwcOnExamReadPage:
    """Provides an authenticated DwcOnExamReadPage session on /masters."""
    rp = DwcOnExamReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.read
@pytest.mark.positive
@pytest.mark.onexam
class TestDwcOnExamReadPos:
    """Master Management test suite for DWC Clinic Read On Examination (3 Positive Test Cases)."""

    def test_tc_read_pos_onexam_dwc_01_accordion_badge_and_keyword_filtering(self, read_page: DwcOnExamReadPage):
        """TC-READ-POS-ONEXAM-DWC-01: Verify ON EXAMINATION (48) Accordion Toggle, Badge Count Accuracy & Sidebar Keyword Filtering."""
        read_page.verify_accordion_badge_and_keyword_filtering("TC-READ-POS-ONEXAM-DWC-01")

    def test_tc_read_pos_onexam_dwc_02_column_sorting(self, read_page: DwcOnExamReadPage):
        """TC-READ-POS-ONEXAM-DWC-02: Verify Ascending & Descending UI Sorting on Primary Name/Position Column and Status Column."""
        read_page.verify_column_sorting("TC-READ-POS-ONEXAM-DWC-02")

    def test_tc_read_pos_onexam_dwc_03_patient_onexam_integration(self, read_page: DwcOnExamReadPage):
        """TC-READ-POS-ONEXAM-DWC-03: Verify Active DWC On Examination Masters Populate DWC Patient On Examination Dropdowns (Inactive Excluded)."""
        read_page.verify_dwc_patient_onexam_integration("TC-READ-POS-ONEXAM-DWC-03")
