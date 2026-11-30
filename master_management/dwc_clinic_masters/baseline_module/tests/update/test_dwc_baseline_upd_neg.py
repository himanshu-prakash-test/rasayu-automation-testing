"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (UPDATE Negative Operations).
Validates TC-UPD-NEG-MASTER-DWC-01, 02, 03, 04, 06, 07 (6 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_update_page import DwcBaselineMasterUpdatePage
except ImportError:
    from ...pages.dwc_update_page import DwcBaselineMasterUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcBaselineMasterUpdatePage:
    """Provides an authenticated DwcBaselineMasterUpdatePage session on /masters."""
    up = DwcBaselineMasterUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.negative
@pytest.mark.baseline
class TestDwcBaselineUpdNeg:
    """Negative test suite for DWC Baseline Master Update operations (6 Test Cases)."""

    def test_tc_upd_neg_master_dwc_01_clear_mandatory_name(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-01: Clear mandatory field or enter whitespace only & save (Disease Type)."""
        update_page.execute_negative_clear_mandatory("TC-UPD-NEG-MASTER-DWC-01")

    def test_tc_upd_neg_master_dwc_02_clear_child_name(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-02: Clear mandatory child name field & save (Disease Subtype)."""
        update_page.execute_negative_clear_child("TC-UPD-NEG-MASTER-DWC-02")

    def test_tc_upd_neg_master_dwc_03_clear_parent_dropdown(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-03: Clear/deselect mandatory parent dropdown & save (Disease Subtype)."""
        update_page.execute_negative_clear_parent("TC-UPD-NEG-MASTER-DWC-03")

    def test_tc_upd_neg_master_dwc_04_duplicate_name(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-04: Update record with duplicate or case-variant master name (Disease Type)."""
        update_page.execute_negative_duplicate_name("TC-UPD-NEG-MASTER-DWC-04")

    def test_tc_upd_neg_master_dwc_06_boundary_and_xss(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-06: Verify Special Characters / XSS & Max-Length Boundary Validation on Update."""
        update_page.execute_negative_length_and_xss("TC-UPD-NEG-MASTER-DWC-06")

    def test_tc_upd_neg_master_dwc_07_rapid_double_click(self, update_page: DwcBaselineMasterUpdatePage):
        """TC-UPD-NEG-MASTER-DWC-07: Rapid double-click on Save button during update (Koshtha)."""
        update_page.execute_negative_double_click("TC-UPD-NEG-MASTER-DWC-07")
