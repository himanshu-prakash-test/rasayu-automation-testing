"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (READ Negative Operations).
Validates TC-READ-NEG-ONEXAM-RAC-01 (1 Test Case).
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
@pytest.mark.negative
@pytest.mark.onexam
class TestRacOnExamReadNeg:
    """Negative test suite for RAC On Examination Master Read operations (1 Test Case)."""

    def test_tc_read_neg_onexam_rac_01_clinic_isolation(self, read_page: RacOnExamReadPage):
        """TC-READ-NEG-ONEXAM-RAC-01: Verify Clinic Isolation Between RAC ON EXAMINATION (22) and DWC ON EXAMINATION (48)."""
        read_page.execute_clinic_isolation_verification("TC-READ-NEG-ONEXAM-RAC-01")
