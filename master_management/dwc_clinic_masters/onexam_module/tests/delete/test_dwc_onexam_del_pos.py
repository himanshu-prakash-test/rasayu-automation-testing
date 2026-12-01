"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (DELETE Positive Operations).
Validates TC-DEL-POS-ONEXAM-DWC-01 and TC-DEL-POS-ONEXAM-DWC-02 (2 Test Cases).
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
@pytest.mark.positive
@pytest.mark.onexam
class TestDwcOnExamDelPos:
    """Master Management test suite for DWC Clinic Delete On Examination (2 Positive Test Cases)."""

    def test_tc_del_pos_onexam_dwc_01_dependent_child_records(self, delete_page: DwcOnExamDeletePage):
        """TC-DEL-POS-ONEXAM-DWC-01: Delete Dependent Child Records without Affecting Parents."""
        delete_page.execute_dependent_child_delete("TC-DEL-POS-ONEXAM-DWC-01")

    def test_tc_del_pos_onexam_dwc_02_clinical_groups_delete(self, delete_page: DwcOnExamDeletePage):
        """TC-DEL-POS-ONEXAM-DWC-02: Delete Unused Records across Dermatology/Acanthosis, Breast/Lymph Node & Pelvic/Gynecological Masters."""
        delete_page.execute_clinical_groups_delete("TC-DEL-POS-ONEXAM-DWC-02")
