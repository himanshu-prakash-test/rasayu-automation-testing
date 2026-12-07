"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (READ Positive Operations).
Validates TC-POS-DWC-READ-01 through TC-POS-DWC-READ-08 (8 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_read_page import DwcAllReadPage
except ImportError:
    from ...pages.dwc_all_read_page import DwcAllReadPage


@pytest.fixture
def read_page(authenticated_page: Page) -> DwcAllReadPage:
    """Provides an authenticated DwcAllReadPage session on /masters with DWC active."""
    rp = DwcAllReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.read
@pytest.mark.positive
class TestDwcAllReadPos:
    """Positive test suite for DWC All Other Remaining Modules Read operations (8 Test Cases)."""

    def test_tc_pos_dwc_read_01_physician_reports_ayurvedic(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-01: Verify Header, Subtitle & Grid Rendering in Physician Opinion, Reports & Ayurvedic."""
        read_page.execute_read_pos_01_physician_reports_ayurvedic("TC-POS-DWC-READ-01")

    def test_tc_pos_dwc_read_02_biochemical_imaging_badges(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-02: Verify Biochemical & Imaging Sub-Modules Grid & Badges."""
        read_page.execute_read_pos_02_biochemical_imaging_badges("TC-POS-DWC-READ-02")

    def test_tc_pos_dwc_read_03_search_and_sort(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-03: Search & Sort Within Biochemical & Imaging Master Grid."""
        read_page.execute_read_pos_03_search_and_sort("TC-POS-DWC-READ-03")

    def test_tc_pos_dwc_read_04_certificates_diet(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-04: Read Records Across Certificates & Diet Sub-Modules."""
        read_page.execute_read_pos_04_certificates_and_diet("TC-POS-DWC-READ-04")

    def test_tc_pos_dwc_read_05_case_closure_all(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-05: Read Records Across All 6 Case Closure Sub-Modules."""
        read_page.execute_read_pos_05_case_closure_all("TC-POS-DWC-READ-05")

    def test_tc_pos_dwc_read_06_menstrual_lifestyle_diet(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-06: Read Records Across Menstrual & PMS, Lifestyle & Diet / Intake Sub-Modules."""
        read_page.execute_read_pos_06_menstrual_lifestyle_diet("TC-POS-DWC-READ-06")

    def test_tc_pos_dwc_read_07_sidebar_search_pagination(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-07: Sidebar Search & Pagination Controls Across Large DWC Groups."""
        read_page.execute_read_pos_07_sidebar_search_and_pagination("TC-POS-DWC-READ-07")

    def test_tc_pos_dwc_read_08_questionnaires_history(self, read_page: DwcAllReadPage):
        """TC-POS-DWC-READ-08: Read Records & Audit History in Questionnaires and DWC Masters."""
        read_page.execute_read_pos_08_questionnaires_and_history("TC-POS-DWC-READ-08")
