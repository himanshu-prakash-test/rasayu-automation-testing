"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (UPDATE Positive Operations).
Validates TC-POS-DWC-UPD-01 through TC-POS-DWC-UPD-06 (6 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_update_page import DwcAllUpdatePage
except ImportError:
    from ...pages.dwc_all_update_page import DwcAllUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcAllUpdatePage:
    """Provides an authenticated DwcAllUpdatePage session on /masters with DWC active."""
    up = DwcAllUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.positive
class TestDwcAllUpdPos:
    """Positive test suite for DWC All Other Remaining Modules Update operations (6 Test Cases)."""

    def test_tc_pos_dwc_upd_01_physician_reports_ayurvedic(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-01: Edit Record in Physician Opinion, Reports & Ayurvedic Masters."""
        update_page.execute_upd_pos_01_physician_reports_ayurvedic("TC-POS-DWC-UPD-01")

    def test_tc_pos_dwc_upd_02_biochemical_imaging(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-02: Edit Record & Mapping in Biochemical & Imaging Sub-Modules."""
        update_page.execute_upd_pos_02_biochemical_imaging("TC-POS-DWC-UPD-02")

    def test_tc_pos_dwc_upd_03_certificates_diet(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-03: Edit Records in Certificates & Diet Sub-Modules."""
        update_page.execute_upd_pos_03_certificates_diet("TC-POS-DWC-UPD-03")

    def test_tc_pos_dwc_upd_04_case_closure_status_toggle(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-04: Edit Record & Toggle Status (Active / Inactive) in Case Closure."""
        update_page.execute_upd_pos_04_case_closure_status_toggle("TC-POS-DWC-UPD-04")

    def test_tc_pos_dwc_upd_05_menstrual_lifestyle_diet(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-05: Edit Records in Menstrual & PMS, Lifestyle & Diet / Intake Sub-Modules."""
        update_page.execute_upd_pos_05_menstrual_lifestyle_diet("TC-POS-DWC-UPD-05")

    def test_tc_pos_dwc_upd_06_questionnaires(self, update_page: DwcAllUpdatePage):
        """TC-POS-DWC-UPD-06: Edit Records in Questionnaires Sub-Modules."""
        update_page.execute_upd_pos_06_questionnaires("TC-POS-DWC-UPD-06")
