"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (READ Negative Operations).
Validates TC-READ-NEG-ONEXAM-DWC-01 (1 Test Case).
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
@pytest.mark.negative
@pytest.mark.onexam
class TestDwcOnExamReadNeg:
    """Negative test suite for DWC On Examination Master Read operations (1 Test Case)."""

    def test_tc_read_neg_onexam_dwc_01_clinic_isolation(self, read_page: DwcOnExamReadPage):
        """TC-READ-NEG-ONEXAM-DWC-01: Verify Clinic Isolation Between DWC ON EXAMINATION (48) and RAC ON EXAMINATION (22)."""
        read_page.verify_clinic_isolation_dwc_vs_rac("TC-READ-NEG-ONEXAM-DWC-01")
