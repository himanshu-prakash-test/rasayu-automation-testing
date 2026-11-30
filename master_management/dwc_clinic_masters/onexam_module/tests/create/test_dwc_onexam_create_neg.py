"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (CREATE Negative Operations).
Validates TC-CREATE-NEG-ONEXAM-DWC-01 and TC-CREATE-NEG-ONEXAM-DWC-02 (2 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_create_page import DwcOnExamCreatePage
except ImportError:
    from ...pages.dwc_onexam_create_page import DwcOnExamCreatePage


@pytest.fixture
def master_page(authenticated_page: Page) -> DwcOnExamCreatePage:
    """Provides an authenticated DwcOnExamCreatePage session on /masters."""
    mp = DwcOnExamCreatePage(authenticated_page)
    mp.navigate_to_masters_page()
    return mp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.create
@pytest.mark.negative
@pytest.mark.onexam
class TestDwcOnExamCreateNeg:
    """Negative test suite for DWC On Examination Master Create operations (2 Test Cases)."""

    def test_tc_create_neg_onexam_dwc_01_dependent_mandatory_fields(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-NEG-ONEXAM-DWC-01: Validate Mandatory Fields on Dependent On Examination Masters (Genital Parameter, Lymph Node Finding, Palpation Finding & Percussion Finding)."""
        master_page.execute_dependent_mandatory_validation("TC-CREATE-NEG-ONEXAM-DWC-01")

    def test_tc_create_neg_onexam_dwc_02_duplicate_and_case_variant(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-NEG-ONEXAM-DWC-02: Block Duplicate & Case-Variant Master Names on Create across DWC On Examination Masters (BP Position)."""
        master_page.execute_duplicate_validation("TC-CREATE-NEG-ONEXAM-DWC-02")
