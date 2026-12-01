"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (UPDATE Negative Operations).
Validates TC-UPD-NEG-ONEXAM-RAC-01 (1 Test Case).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_rac_on_examination' sheet.
Follows baseline_module coding standards and execution flow.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.rac_clinic_masters.onexam_module.pages.rac_onexam_update_page import RacOnExamUpdatePage
except ImportError:
    from ...pages.rac_onexam_update_page import RacOnExamUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> RacOnExamUpdatePage:
    """Provides an authenticated RacOnExamUpdatePage session on /masters with RAC clinic active."""
    up = RacOnExamUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.update
@pytest.mark.negative
@pytest.mark.onexam
class TestRacOnExamUpdNeg:
    """Negative test suite for RAC On Examination Master Update operations (1 Test Case)."""

    def test_tc_upd_neg_onexam_rac_01_duplicate_update(self, update_page: RacOnExamUpdatePage):
        """TC-UPD-NEG-ONEXAM-RAC-01: Block Duplicate & Case-Variant Master Names on Update across On Examination Masters."""
        update_page.execute_duplicate_update_validation("TC-UPD-NEG-ONEXAM-RAC-01")
