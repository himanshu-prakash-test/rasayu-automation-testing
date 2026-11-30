"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (CREATE Negative Operations).
Validates TC-CREATE-NEG-ONEXAM-RAC-01 and TC-CREATE-NEG-ONEXAM-RAC-02 (2 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_rac_on_examination' sheet.
Follows baseline_module coding standards and execution flow.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.rac_clinic_masters.onexam_module.pages.rac_onexam_create_page import RacOnExamCreatePage
except ImportError:
    from ...pages.rac_onexam_create_page import RacOnExamCreatePage


@pytest.fixture
def create_page(authenticated_page: Page) -> RacOnExamCreatePage:
    """Provides an authenticated RacOnExamCreatePage session on /masters with RAC clinic active."""
    cp = RacOnExamCreatePage(authenticated_page)
    cp.navigate_to_masters_page()
    return cp


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.create
@pytest.mark.negative
@pytest.mark.onexam
class TestRacOnExamCreateNeg:
    """Negative test suite for RAC On Examination Master Create operations (2 Test Cases)."""

    def test_tc_create_neg_onexam_rac_01_mandatory_fields(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-NEG-ONEXAM-RAC-01: Validate Mandatory Fields on Dependent On Examination Masters."""
        create_page.execute_dependent_mandatory_validation("TC-CREATE-NEG-ONEXAM-RAC-01")

    def test_tc_create_neg_onexam_rac_02_duplicate_names(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-NEG-ONEXAM-RAC-02: Block Duplicate & Case-Variant Master Names on Create across On Examination Masters."""
        create_page.execute_duplicate_validation("TC-CREATE-NEG-ONEXAM-RAC-02")
