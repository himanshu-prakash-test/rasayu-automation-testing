"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (CREATE Positive Operations).
Validates TC-CREATE-POS-ONEXAM-DWC-01 to TC-CREATE-POS-ONEXAM-DWC-06 (6 Test Cases).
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
@pytest.mark.positive
@pytest.mark.onexam
class TestDwcOnExamCreatePos:
    """Master Management test suite for DWC Clinic Create On Examination (6 Positive Test Cases)."""

    def test_tc_create_pos_onexam_dwc_01_accordion_navigation(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-01: Verify Navigation and Expansion of ON EXAMINATION (48) Accordion under DWC Clinic Masters."""
        master_page.verify_navigation_and_accordion_expansion("TC-CREATE-POS-ONEXAM-DWC-01")

    def test_tc_create_pos_onexam_dwc_02_vitals_multi_record_create(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-02: Create records across Vitals, Pulse & Ashtavidha Pariksha Masters (Mandatory & Optional Description)."""
        master_page.execute_vitals_multi_record_create("TC-CREATE-POS-ONEXAM-DWC-02")

    def test_tc_create_pos_onexam_dwc_03_systemic_derm_standalone(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-03: Create records across Systemic, Dermatology, Hirsutism, Acanthosis & Acne Standalone Masters."""
        master_page.execute_standalone_record_create("TC-CREATE-POS-ONEXAM-DWC-03")

    def test_tc_create_pos_onexam_dwc_04_breast_pelvic_standalone(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-04: Create records across Breast, Lymph Node & Pelvic/Gynecological Standalone Masters."""
        master_page.execute_standalone_record_create("TC-CREATE-POS-ONEXAM-DWC-04")

    def test_tc_create_pos_onexam_dwc_05_dependent_child_records(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-05: Create Dependent On Examination Child Records (Palpation Finding, Percussion Finding, Genital Parameter & Lymph Node Finding)."""
        master_page.execute_dependent_child_create("TC-CREATE-POS-ONEXAM-DWC-05")

    def test_tc_create_pos_onexam_dwc_06_inactive_parent_filtering(self, master_page: DwcOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-DWC-06: Verify Inactive Parent Records are Excluded from Dependent On Examination Dropdowns on Create."""
        master_page.verify_inactive_parent_excluded_from_dropdown("TC-CREATE-POS-ONEXAM-DWC-06")
