"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (READ Positive Operations).
Validates TC-READ-POS-ONEXAM-RAC-01, TC-READ-POS-ONEXAM-RAC-02, and TC-READ-POS-ONEXAM-RAC-03 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_rac_on_examination' sheet.
Follows baseline_module coding standards and execution flow.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.rac_clinic_masters.onexam_module.pages.rac_onexam_read_page import RacOnExamReadPage
except ImportError:
    from ...pages.rac_onexam_read_page import RacOnExamReadPage


@pytest.fixture
def read_page(authenticated_page: Page) -> RacOnExamReadPage:
    """Provides an authenticated RacOnExamReadPage session on /masters with RAC clinic active."""
    rp = RacOnExamReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.read
@pytest.mark.positive
@pytest.mark.onexam
class TestRacOnExamReadPos:
    """Positive test suite for RAC On Examination Master Read operations (3 Test Cases)."""

    def test_tc_read_pos_onexam_rac_01_accordion_filtering(self, read_page: RacOnExamReadPage):
        """TC-READ-POS-ONEXAM-RAC-01: Verify ON EXAMINATION (22) Accordion Toggle, Badge Count Accuracy & Sidebar Keyword Filtering."""
        read_page.execute_sidebar_keyword_filtering("TC-READ-POS-ONEXAM-RAC-01")

    def test_tc_read_pos_onexam_rac_02_column_sorting(self, read_page: RacOnExamReadPage):
        """TC-READ-POS-ONEXAM-RAC-02: Verify Ascending & Descending UI Sorting on Primary Name/Position Column and Status Column."""
        read_page.execute_column_sorting_verification("TC-READ-POS-ONEXAM-RAC-02")

    def test_tc_read_pos_onexam_rac_03_patient_sync(self, read_page: RacOnExamReadPage):
        """TC-READ-POS-ONEXAM-RAC-03: Verify Active RAC On Examination Masters Populate RAC Patient On Examination Dropdowns."""
        read_page.execute_patient_onexam_sync_verification("TC-READ-POS-ONEXAM-RAC-03")
