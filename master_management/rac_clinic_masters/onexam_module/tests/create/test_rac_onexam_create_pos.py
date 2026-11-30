"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (CREATE Positive Operations).
Validates TC-CREATE-POS-ONEXAM-RAC-01 through TC-CREATE-POS-ONEXAM-RAC-06 (6 Test Cases).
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
@pytest.mark.positive
@pytest.mark.onexam
class TestRacOnExamCreatePos:
    """Positive test suite for RAC On Examination Master Create operations (6 Test Cases)."""

    def test_tc_create_pos_onexam_rac_01_accordion_navigation(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-01: Verify Navigation and Expansion of ON EXAMINATION (22) Accordion under RAC Clinic Masters."""
        create_page.verify_navigation_and_accordion_expansion("TC-CREATE-POS-ONEXAM-RAC-01")

    def test_tc_create_pos_onexam_rac_02_vitals_multi_record_create(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-02: Create records across Vitals, Vision Scale & Pulse Masters (Mandatory & Optional Description)."""
        create_page.execute_vitals_multi_record_create("TC-CREATE-POS-ONEXAM-RAC-02")

    def test_tc_create_pos_onexam_rac_03_ashtavidha_record_create(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-03: Create records across Ashtavidha Pariksha & Frequency Unit Masters (Mandatory & Optional Description)."""
        create_page.execute_ashtavidha_record_create("TC-CREATE-POS-ONEXAM-RAC-03")

    def test_tc_create_pos_onexam_rac_04_standalone_record_create(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-04: Create records across Systemic, Palpation Grade, Percussion & Photo Site Standalone Masters."""
        create_page.execute_standalone_record_create("TC-CREATE-POS-ONEXAM-RAC-04")

    def test_tc_create_pos_onexam_rac_05_dependent_child_record_create(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-05: Create Dependent On Examination Child Records (Palpation Finding & Percussion Finding)."""
        create_page.execute_dependent_child_record_create("TC-CREATE-POS-ONEXAM-RAC-05")

    def test_tc_create_pos_onexam_rac_06_inactive_parent_excluded(self, create_page: RacOnExamCreatePage):
        """TC-CREATE-POS-ONEXAM-RAC-06: Verify Inactive Parent Regions are Excluded from Dropdowns on Create."""
        create_page.verify_inactive_parent_excluded_from_dropdown("TC-CREATE-POS-ONEXAM-RAC-06")
