"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (UPDATE Negative Operations).
Validates TC-UPD-NEG-ONEXAM-DWC-01 (1 Test Case).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_update_page import DwcOnExamUpdatePage
except ImportError:
    from ...pages.dwc_onexam_update_page import DwcOnExamUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcOnExamUpdatePage:
    """Provides an authenticated DwcOnExamUpdatePage session on /masters."""
    up = DwcOnExamUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.negative
@pytest.mark.onexam
class TestDwcOnExamUpdNeg:
    """Negative test suite for DWC On Examination Master Update operations (1 Test Case)."""

    def test_tc_upd_neg_onexam_dwc_01_duplicate_and_case_variant(self, update_page: DwcOnExamUpdatePage):
        """TC-UPD-NEG-ONEXAM-DWC-01: Block Duplicate & Case-Variant Master Names on Update across DWC On Examination Masters (BP Position)."""
        update_page.execute_duplicate_update_validation("TC-UPD-NEG-ONEXAM-DWC-01")
