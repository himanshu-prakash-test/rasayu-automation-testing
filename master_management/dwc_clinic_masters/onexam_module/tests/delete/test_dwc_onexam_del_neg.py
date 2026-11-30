"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (DELETE Negative Operations).
Validates TC-DEL-NEG-ONEXAM-DWC-01 and TC-DEL-NEG-ONEXAM-DWC-02 (2 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_delete_page import DwcOnExamDeletePage
except ImportError:
    from ...pages.dwc_onexam_delete_page import DwcOnExamDeletePage


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcOnExamDeletePage:
    """Provides an authenticated DwcOnExamDeletePage session on /masters."""
    dp = DwcOnExamDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.delete
@pytest.mark.negative
@pytest.mark.onexam
class TestDwcOnExamDelNeg:
    """Negative test suite for DWC On Examination Master Delete operations (2 Test Cases)."""

    def test_tc_del_neg_onexam_dwc_01_parent_referential_check(self, delete_page: DwcOnExamDeletePage):
        """TC-DEL-NEG-ONEXAM-DWC-01: Block Deletion of Genital Site, Lymph Node, Palpation Region or Percussion Region Parent Linked to Active Child Records."""
        delete_page.execute_parent_linked_referential_check("TC-DEL-NEG-ONEXAM-DWC-01")

    def test_tc_del_neg_onexam_dwc_02_patient_referential_check(self, delete_page: DwcOnExamDeletePage):
        """TC-DEL-NEG-ONEXAM-DWC-02: Block Deletion of On Examination Master Record Linked to DWC Patient On Examination Records."""
        delete_page.execute_patient_linked_referential_check("TC-DEL-NEG-ONEXAM-DWC-02")
