"""
Master Management Automation Test Suite: DWC Clinic - Baseline Module (READ Positive Operations).
Validates TC-READ-POS-MASTER-DWC-01 to TC-READ-POS-MASTER-DWC-11 (11 Test Cases).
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
@pytest.mark.positive
@pytest.mark.baseline
class TestDwcBaselineReadPos:
    """Master Management test suite for DWC Clinic Read Baseline (11 Positive Test Cases)."""

    @pytest.mark.smoke
    def test_tc_read_pos_master_dwc_01_accordion_badge_count(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-01: Verify DISEASE AT BASELINE accordion expands/collapses and badge count matches."""
        read_page.verify_accordion_badge_count("TC-READ-POS-MASTER-DWC-01")

    def test_tc_read_pos_master_dwc_02_key_masters_presence(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-02: Verify selecting master under DISEASE AT BASELINE renders standard table & controls."""
        read_page.verify_key_masters_presence("TC-READ-POS-MASTER-DWC-02")

    def test_tc_read_pos_master_dwc_03_table_structure_and_styling(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-03: Verify column alignment, null placeholders, and status pill styling."""
        read_page.verify_table_structure_and_styling("TC-READ-POS-MASTER-DWC-03")

    def test_tc_read_pos_master_dwc_04_sidebar_search_filtering(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-04: Verify that sidebar search input filters master links dynamically."""
        read_page.verify_sidebar_search_filtering("TC-READ-POS-MASTER-DWC-04")

    def test_tc_read_pos_master_dwc_05_table_search_filtering(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-05: Verify that master table search bar filters rows accurately."""
        read_page.verify_table_search_filtering("TC-READ-POS-MASTER-DWC-05")

    def test_tc_read_pos_master_dwc_06_status_column_sorting(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-06: Verify ascending and descending UI sorting on the Status column."""
        read_page.verify_status_column_sorting("TC-READ-POS-MASTER-DWC-06")

    def test_tc_read_pos_master_dwc_07_pagination_controls(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-07: Verify page navigation arrows and page-size dropdown behavior."""
        read_page.verify_pagination_controls("TC-READ-POS-MASTER-DWC-07")

    def test_tc_read_pos_master_dwc_08_history_modal_read_only(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-08: Verify clicking History button opens audit log modal."""
        read_page.verify_history_modal_read_only("TC-READ-POS-MASTER-DWC-08")

    def test_tc_read_pos_master_dwc_09_patient_baseline_active_sync(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-09: Verify active DWC baseline master rendering."""
        read_page.verify_patient_baseline_active_sync("TC-READ-POS-MASTER-DWC-09")

    def test_tc_read_pos_master_dwc_10_reload_persistence(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-10: Verify that master records remain intact after full page reload."""
        read_page.verify_reload_persistence("TC-READ-POS-MASTER-DWC-10")

    def test_tc_read_pos_master_dwc_11_quick_jump_ctrl_k(self, read_page: DwcBaselineMasterReadPage):
        """TC-READ-POS-MASTER-DWC-11: Verify Quick-Jump shortcut Ctrl + K."""
        read_page.verify_quick_jump_ctrl_k("TC-READ-POS-MASTER-DWC-11")
