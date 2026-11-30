"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (CREATE Positive Operations).
Validates TC-CREATE-POS-MASTER-DWC-01 to TC-CREATE-POS-MASTER-DWC-13 (13 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_create_page import DwcBaselineMasterCreatePage
except ImportError:
    from ...pages.dwc_create_page import DwcBaselineMasterCreatePage


@pytest.fixture
def master_page(authenticated_page: Page) -> DwcBaselineMasterCreatePage:
    """Provides an authenticated DwcBaselineMasterCreatePage session on /masters."""
    mp = DwcBaselineMasterCreatePage(authenticated_page)
    mp.navigate_to_baseline_master_home()
    return mp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.create
@pytest.mark.positive
@pytest.mark.baseline
class TestDwcBaselineCreatePos:
    """Master Management test suite for DWC Clinic Create Baseline (13 Positive Test Cases)."""

    def test_tc_create_pos_master_dwc_01_admin_navigation(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-01: Verify Admin Login and Navigation to DWC Clinic Disease at Baseline Master Module."""
        master_page.verify_admin_navigation("TC-CREATE-POS-MASTER-DWC-01")

    def test_tc_create_pos_master_dwc_02_mandatory_only_marital_status(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-02: Create with only mandatory field filled (Disease at Baseline — Standalone)."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-02")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-02")

    def test_tc_create_pos_master_dwc_03_dependent_disease_subtype(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-03: Create with mandatory + optional fields filled (Disease at Baseline — Standalone / Dependent Subtype)."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-03")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-03")

    def test_tc_create_pos_master_dwc_04_comorbidity(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-04: Create with all mandatory fields filled (Disease at Baseline — Dependent / Comorbidity)."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-04")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-04")

    def test_tc_create_pos_master_dwc_05_inactive_agni_vikriti(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-05: Verify Inactive parent records / Create Inactive record (Agni Vikriti)."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-05")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-05")

    def test_tc_create_pos_master_dwc_06_keyboard_shortcut_prakriti(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-06: Default Status & creating record using keyboard shortcut Alt + S (Prakriti)."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-06")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-06")

    def test_tc_create_pos_master_dwc_07_counter_update_allergy_type(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-07: Table row, entry counter & action icons update immediately on Create."""
        master_page.execute_counter_update_test("TC-CREATE-POS-MASTER-DWC-07")

    def test_tc_create_pos_master_dwc_08_pagination_rollover_medicine_generic(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-08: Save record using keyboard shortcut (Alt + S) / Medicine Generic entry."""
        master_page.execute_pagination_rollover_test("TC-CREATE-POS-MASTER-DWC-08")

    def test_tc_create_pos_master_dwc_09_dependent_medicine_brand(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-09: Pagination rollover upon creating 16th record / Medicine Brand dependent."""
        master_page.create_master_record_from_test_data("TC-CREATE-POS-MASTER-DWC-09")
        master_page.verify_master_record_in_list("TC-CREATE-POS-MASTER-DWC-09")

    def test_tc_create_pos_master_dwc_10_search_filter_active_koshtha(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-10: Create record while Search filter or Column Sort is active (Koshtha)."""
        master_page.execute_search_active_create_test("TC-CREATE-POS-MASTER-DWC-10")

    def test_tc_create_pos_master_dwc_11_refresh_persistence_occupation(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-11: UI persistence after browser refresh F5 (Occupation)."""
        master_page.execute_refresh_persistence_test("TC-CREATE-POS-MASTER-DWC-11")

    def test_tc_create_pos_master_dwc_12_history_modal_family_history(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-12: History modal reflects newly created record (Family History)."""
        master_page.execute_history_modal_test("TC-CREATE-POS-MASTER-DWC-12")

    def test_tc_create_pos_master_dwc_13_modal_state_reset_switching_masters(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-POS-MASTER-DWC-13: Clean modal state when switching between DWC Baseline masters."""
        master_page.execute_modal_reset_test("TC-CREATE-POS-MASTER-DWC-13")
