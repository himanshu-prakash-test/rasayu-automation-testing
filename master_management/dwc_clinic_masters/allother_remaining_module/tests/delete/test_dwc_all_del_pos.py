"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (DELETE Positive Operations).
Validates TC-POS-DWC-DEL-01 through TC-POS-DWC-DEL-05 (5 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_delete_page import DwcAllDeletePage
except ImportError:
    from ...pages.dwc_all_delete_page import DwcAllDeletePage


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcAllDeletePage:
    """Provides an authenticated DwcAllDeletePage session on /masters with DWC active."""
    dp = DwcAllDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.delete
@pytest.mark.positive
class TestDwcAllDelPos:
    """Positive test suite for DWC All Other Remaining Modules Delete operations (5 Test Cases)."""

    def test_tc_pos_dwc_del_01_physician_reports_certs_ayurvedic(self, delete_page: DwcAllDeletePage):
        """TC-POS-DWC-DEL-01: Delete Unreferenced Record in Physician Opinion, Reports, Certificates & Ayurvedic."""
        delete_page.execute_del_pos_01_physician_reports_certs_ayurvedic("TC-POS-DWC-DEL-01")

    def test_tc_pos_dwc_del_02_biochemical_imaging_diet(self, delete_page: DwcAllDeletePage):
        """TC-POS-DWC-DEL-02: Delete Unreferenced Record in Biochemical & Imaging and Diet."""
        delete_page.execute_del_pos_02_biochemical_imaging_diet("TC-POS-DWC-DEL-02")

    def test_tc_pos_dwc_del_03_case_closure(self, delete_page: DwcAllDeletePage):
        """TC-POS-DWC-DEL-03: Delete Unreferenced Record in Case Closure."""
        delete_page.execute_del_pos_03_case_closure("TC-POS-DWC-DEL-03")

    def test_tc_pos_dwc_del_04_menstrual_lifestyle_diet(self, delete_page: DwcAllDeletePage):
        """TC-POS-DWC-DEL-04: Delete Unreferenced Record in Menstrual & PMS, Lifestyle & Diet / Intake."""
        delete_page.execute_del_pos_04_menstrual_lifestyle_diet("TC-POS-DWC-DEL-04")

    def test_tc_pos_dwc_del_05_questionnaires(self, delete_page: DwcAllDeletePage):
        """TC-POS-DWC-DEL-05: Delete Unreferenced Record in Questionnaires."""
        delete_page.execute_del_pos_05_questionnaires("TC-POS-DWC-DEL-05")
