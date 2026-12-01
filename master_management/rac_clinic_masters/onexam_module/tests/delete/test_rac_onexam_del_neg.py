"""
Master Management Automation Test Suite: RAC Clinic - On Examination Module (DELETE Negative Operations).
Validates TC-DEL-NEG-ONEXAM-RAC-01 and TC-DEL-NEG-ONEXAM-RAC-02 (2 Test Cases).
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
@pytest.mark.negative
@pytest.mark.onexam
class TestRacOnExamDelNeg:
    """Negative test suite for RAC On Examination Master Delete operations (2 Test Cases)."""

    def test_tc_del_neg_onexam_rac_01_parent_referential_check(self, delete_page: RacOnExamDeletePage):
        """TC-DEL-NEG-ONEXAM-RAC-01: Block Deletion of Palpation Region or Percussion Region Parent Linked to Active Child Findings."""
        delete_page.execute_parent_linked_referential_check("TC-DEL-NEG-ONEXAM-RAC-01")

    def test_tc_del_neg_onexam_rac_02_patient_referential_check(self, delete_page: RacOnExamDeletePage):
        """TC-DEL-NEG-ONEXAM-RAC-02: Block Deletion of On Examination Master Record Linked to RAC Patient On Examination Records."""
        delete_page.execute_patient_linked_referential_check("TC-DEL-NEG-ONEXAM-RAC-02")
