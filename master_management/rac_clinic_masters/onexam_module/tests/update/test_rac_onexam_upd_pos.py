"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (UPDATE Positive Operations).
Validates TC-UPD-POS-ONEXAM-RAC-01, TC-UPD-POS-ONEXAM-RAC-02, and TC-UPD-POS-ONEXAM-RAC-03 (3 Test Cases).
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
@pytest.mark.positive
@pytest.mark.onexam
class TestRacOnExamUpdPos:
    """Positive test suite for RAC On Examination Master Update operations (3 Test Cases)."""

    def test_tc_upd_pos_onexam_rac_01_standalone_update(self, update_page: RacOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-RAC-01: Update Records across Vitals, Vision Scale, Ashtavidha, Frequency Unit & Palpation Grade Masters."""
        update_page.execute_standalone_update("TC-UPD-POS-ONEXAM-RAC-01")

    def test_tc_upd_pos_onexam_rac_02_dependent_child_update(self, update_page: RacOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-RAC-02: Update Parent Region Mapping & Finding Name on Dependent On Examination Masters."""
        update_page.execute_dependent_child_update("TC-UPD-POS-ONEXAM-RAC-02")

    def test_tc_upd_pos_onexam_rac_03_inactive_parent_excluded(self, update_page: RacOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-RAC-03: Verify Inactive Parent Regions are Excluded from Edit Dropdown on Palpation Finding & Percussion Finding."""
        update_page.verify_inactive_parent_excluded_on_update("TC-UPD-POS-ONEXAM-RAC-03")
