"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (DELETE Positive Operations).
Validates TC-DEL-POS-ONEXAM-RAC-01 and TC-DEL-POS-ONEXAM-RAC-02 (2 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_rac_on_examination' sheet.
Follows baseline_module coding standards and execution flow.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.rac_clinic_masters.onexam_module.pages.rac_onexam_delete_page import RacOnExamDeletePage
except ImportError:
    from ...pages.rac_onexam_delete_page import RacOnExamDeletePage


@pytest.fixture
def delete_page(authenticated_page: Page) -> RacOnExamDeletePage:
    """Provides an authenticated RacOnExamDeletePage session on /masters with RAC clinic active."""
    dp = RacOnExamDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.delete
@pytest.mark.positive
@pytest.mark.onexam
class TestRacOnExamDelPos:
    """Positive test suite for RAC On Examination Master Delete operations (2 Test Cases)."""

    def test_tc_del_pos_onexam_rac_01_dependent_child_delete(self, delete_page: RacOnExamDeletePage):
        """TC-DEL-POS-ONEXAM-RAC-01: Delete Dependent Child Records without Affecting Parent Regions."""
        delete_page.execute_dependent_child_delete("TC-DEL-POS-ONEXAM-RAC-01")

    def test_tc_del_pos_onexam_rac_02_standalone_delete(self, delete_page: RacOnExamDeletePage):
        """TC-DEL-POS-ONEXAM-RAC-02: Delete Unused Records across Vision Scale, Frequency Unit, Palpation Grade & Photo Site Masters."""
        delete_page.execute_standalone_delete("TC-DEL-POS-ONEXAM-RAC-02")
