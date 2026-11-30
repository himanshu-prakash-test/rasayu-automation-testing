"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (READ Negative Operations).
Validates TC-READ-NEG-MASTER-DWC-01, 02, 04, 05 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_baseline' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_read_page import DwcBaselineMasterReadPage
except ImportError:
    from ...pages.dwc_read_page import DwcBaselineMasterReadPage


@pytest.fixture
def read_page(authenticated_page: Page) -> DwcBaselineMasterReadPage:
    """Provides an authenticated DwcBaselineMasterReadPage session on /masters."""
    rp = DwcBaselineMasterReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.read
@pytest.mark.negative
@pytest.mark.baseline
class TestDwcBaselineReadNeg:
    """Negative test suite for DWC Baseline Master Read operations (4 Test Cases)."""

    def test_tc_read_neg_master_dwc_01_empty_table_search(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-NEG-MASTER-DWC-01: Verify empty-state UI handling when searching non-existent record."""
        read_page.verify_empty_table_search("TC-READ-NEG-MASTER-DWC-01")

    def test_tc_read_neg_master_dwc_02_empty_sidebar_search(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-NEG-MASTER-DWC-02: Verify sidebar empty-state handling when searching unknown master."""
        read_page.verify_empty_sidebar_search("TC-READ-NEG-MASTER-DWC-02")

    def test_tc_read_neg_master_dwc_04_clinic_isolation(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-NEG-MASTER-DWC-04: Verify clinic isolation between DWC and RAC clinic view."""
        read_page.verify_clinic_isolation("TC-READ-NEG-MASTER-DWC-04")

    def test_tc_read_neg_master_dwc_05_invalid_master_route(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-NEG-MASTER-DWC-05: Verify handling of non-existent DWC baseline master URL slug."""
        read_page.verify_invalid_master_route("TC-READ-NEG-MASTER-DWC-05")
