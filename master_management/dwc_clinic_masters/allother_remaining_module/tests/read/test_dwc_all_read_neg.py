"""
Master Management Automation Test Suite: DWC Clinic - All Other Remaining Modules (READ Negative Operations).
Validates TC-NEG-DWC-READ-01 through TC-NEG-DWC-READ-04 (4 Test Cases).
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
@pytest.mark.negative
class TestDwcAllReadNeg:
    """Negative test suite for DWC All Other Remaining Modules Read operations (4 Test Cases)."""

    def test_tc_neg_dwc_read_01_table_non_matching_search(self, read_page: DwcAllReadPage):
        """TC-NEG-DWC-READ-01: Table Search with Non-Matching Term on a DWC Master."""
        read_page.execute_read_neg_01_table_non_matching_search("TC-NEG-DWC-READ-01")

    def test_tc_neg_dwc_read_02_sidebar_non_matching_search(self, read_page: DwcAllReadPage):
        """TC-NEG-DWC-READ-02: Sidebar Search with Non-Matching Term."""
        read_page.execute_read_neg_02_sidebar_non_matching_search("TC-NEG-DWC-READ-02")

    def test_tc_neg_dwc_read_03_single_page_pagination(self, read_page: DwcAllReadPage):
        """TC-NEG-DWC-READ-03: Pagination Navigation on Single-Page DWC Master."""
        read_page.execute_read_neg_03_single_page_pagination_disabled("TC-NEG-DWC-READ-03")

    def test_tc_neg_dwc_read_04_clinic_isolation(self, read_page: DwcAllReadPage):
        """TC-NEG-DWC-READ-04: Switching Between DWC and RAC Toggles Preserves Isolation."""
        read_page.execute_read_neg_04_clinic_isolation("TC-NEG-DWC-READ-04")
