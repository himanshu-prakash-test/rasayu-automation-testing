"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (CREATE Negative Operations).
Validates TC-CREATE-NEG-MASTER-DWC-01 to TC-CREATE-NEG-MASTER-DWC-06 (6 Test Cases).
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
@pytest.mark.negative
@pytest.mark.baseline
class TestDwcBaselineCreateNeg:
    """Negative test suite for DWC Baseline Master Create operations (6 Test Cases)."""

    def test_tc_create_neg_master_dwc_01_blank_mandatory_name(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-01: Submit with mandatory field empty or whitespace only (Disease Type)."""
        master_page.execute_blank_validation_test("TC-CREATE-NEG-MASTER-DWC-01")

    def test_tc_create_neg_master_dwc_02_child_empty_parent_selected(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-02: Submit with name empty & parent selected (Disease Subtype)."""
        master_page.execute_dependent_child_empty_test("TC-CREATE-NEG-MASTER-DWC-02")

    def test_tc_create_neg_master_dwc_03_parent_unselected_child_filled(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-03: Submit with parent unselected & name filled (Disease Subtype)."""
        master_page.execute_dependent_parent_unselected_test("TC-CREATE-NEG-MASTER-DWC-03")

    def test_tc_create_neg_master_dwc_04_duplicate_name_check(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-04: Reject duplicate Comorbidity Name (exact and case-insensitive)."""
        master_page.execute_duplicate_validation_test("TC-CREATE-NEG-MASTER-DWC-04")

    def test_tc_create_neg_master_dwc_05_length_and_xss_boundary(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-05: Enforce max Name length (305 chars) and sanitize XSS in Description."""
        master_page.execute_length_and_xss_test("TC-CREATE-NEG-MASTER-DWC-05")

    def test_tc_create_neg_master_dwc_06_cancel_close_without_saving(self, master_page: DwcBaselineMasterCreatePage):
        """TC-CREATE-NEG-MASTER-DWC-06: Discard unsaved data on Cancel, X icon, or Esc key (Consanguineous)."""
        master_page.execute_cancel_modal_test("TC-CREATE-NEG-MASTER-DWC-06")
