"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (CREATE Positive Operations).
Validates TC-POS-DWC-CREATE-01 through TC-POS-DWC-CREATE-08 (8 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_all' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage
except ImportError:
    from ...pages.dwc_all_master_page import DwcAllMasterPage


@pytest.fixture
def dwc_all_page(authenticated_page: Page) -> DwcAllMasterPage:
    """Provides an authenticated DwcAllMasterPage session on /masters with DWC active."""
    page_obj = DwcAllMasterPage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.create
@pytest.mark.positive
class TestDwcAllCreatePos:
    """Positive test cases for DWC All Other Remaining Modules Create operations (8 Test Cases)."""

    def test_tc_pos_dwc_create_01_physician_reports_ayurvedic(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-01: Create Record with Mandatory Fields in Physician Opinion, Reports & Ayurvedic Masters."""
        dwc_all_page.execute_create_pos_01_physician_reports_ayurvedic("TC-POS-DWC-CREATE-01")

    def test_tc_pos_dwc_create_02_biochemical_imaging(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-02: Create Record Across Biochemical & Imaging Sub-Modules."""
        dwc_all_page.execute_create_pos_02_biochemical_imaging("TC-POS-DWC-CREATE-02")

    def test_tc_pos_dwc_create_03_diagnostic_mapping(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-03: Create Diagnostic Test Mapping in Disease Diagnostic Tests Mapping."""
        dwc_all_page.execute_create_pos_03_diagnostic_mapping("TC-POS-DWC-CREATE-03")

    def test_tc_pos_dwc_create_04_certificates_diet(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-04: Create Template & Mapping Records in Certificates and Diet Modules."""
        dwc_all_page.execute_create_pos_04_certificates_and_diet("TC-POS-DWC-CREATE-04")

    def test_tc_pos_dwc_create_05_case_closure(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-05: Create Record Across Case Closure Sub-Modules."""
        dwc_all_page.execute_create_pos_05_case_closure("TC-POS-DWC-CREATE-05")

    def test_tc_pos_dwc_create_06_menstrual_lifestyle_diet(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-06: Create Standard Master Records in Menstrual & PMS, Lifestyle & Diet / Intake."""
        dwc_all_page.execute_create_pos_06_menstrual_lifestyle_diet("TC-POS-DWC-CREATE-06")

    def test_tc_pos_dwc_create_07_rajaswala_submodules(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-07: Create Rajaswala & Menstrual-Specific Sub-Module Records in Lifestyle & Diet / Intake."""
        dwc_all_page.execute_create_pos_07_rajaswala_submodules("TC-POS-DWC-CREATE-07")

    def test_tc_pos_dwc_create_08_questionnaires(self, dwc_all_page: DwcAllMasterPage):
        """TC-POS-DWC-CREATE-08: Create Questionnaire Master, Disease Mapping & Configuration Template."""
        dwc_all_page.execute_create_pos_08_questionnaires("TC-POS-DWC-CREATE-08")
