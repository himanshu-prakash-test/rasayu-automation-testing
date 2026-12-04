"""
RAC Clinic Masters - ICU Module: READ Operation (Positive Test Suite).
Validates TC-POS-ICU-READ-01 through TC-POS-ICU-READ-09 (9 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_read_page import RacIcuReadPage
except ImportError:
    from ...pages.rac_icu_read_page import RacIcuReadPage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.read
@pytest.mark.positive
class TestRacIcuReadPos:
    """Positive Read test suite for RAC Clinic ICU Masters (9 Test Cases)."""

    def test_tc_pos_icu_read_01_dynamic_header_and_submodule_switching(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-01: Dynamic Header & Grid Switching Across ICU Sub-Modules."""
        icu_read_page.verify_dynamic_header_and_submodule_switching("TC-POS-ICU-READ-01")

    def test_tc_pos_icu_read_02_grid_columns_badges_and_placeholders(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-02: Grid Columns, Status Badges & Empty Description Placeholder."""
        icu_read_page.verify_grid_columns_badges_and_placeholders("TC-POS-ICU-READ-02")

    def test_tc_pos_icu_read_03_sidebar_master_search(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-03: Left Sidebar Master Search (Search masters…)."""
        icu_read_page.verify_sidebar_master_search("TC-POS-ICU-READ-03")

    def test_tc_pos_icu_read_04_table_search_filtering(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-04: Table Search Bar Filtering."""
        icu_read_page.verify_table_search_filtering("TC-POS-ICU-READ-04")

    def test_tc_pos_icu_read_05_status_column_sort_toggle(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-05: Status Column Sort Toggle."""
        icu_read_page.verify_status_column_sort_toggle("TC-POS-ICU-READ-05")

    def test_tc_pos_icu_read_06_pagination_controls_and_page_size(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-06: Pagination Controls & Page Size Dropdown."""
        icu_read_page.verify_pagination_controls_and_page_size("TC-POS-ICU-READ-06")

    def test_tc_pos_icu_read_07_view_audit_history(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-07: View Audit History Logs."""
        icu_read_page.verify_audit_history_view("TC-POS-ICU-READ-07")

    def test_tc_pos_icu_read_08_accordion_and_sidebar_collapse(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-08: Collapse & Expand ICU Accordion and Main Sidebar."""
        icu_read_page.verify_accordion_and_sidebar_collapse("TC-POS-ICU-READ-08")

    def test_tc_pos_icu_read_09_quick_search_shortcut_ctrl_k(self, icu_read_page: RacIcuReadPage):
        """TC-POS-ICU-READ-09: Trigger Quick Search via Keyboard Shortcut (Ctrl + K)."""
        icu_read_page.verify_quick_search_shortcut_ctrl_k("TC-POS-ICU-READ-09")
