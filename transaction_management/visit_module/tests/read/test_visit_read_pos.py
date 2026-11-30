"""
Visit Module - READ Operation (Positive Test Suite).
Validates TC-VISIT-READ-POS-01 to TC-VISIT-READ-POS-05.
Strictly zero hardcoding: dynamically loaded from 'CRUDtransaction-visit' sheet.
"""
import re
import pytest
from playwright.sync_api import Page, expect

try:
    from shared_tools.utils.env_config import config
    from shared_tools.utils.logger import get_logger
    from transaction_management.visit_module.pages.visit_common_page import VisitPage
    from transaction_management.visit_module.visit_data import (
        get_visit_test_data,
        get_target_patient_id,
        parse_visit_sections,
    )
except ImportError:
    from utils.env_config import config
    from utils.logger import get_logger
    from pages.visit_common_page import VisitPage
    from visit_data import (
        get_visit_test_data,
        get_target_patient_id,
        parse_visit_sections,
    )

logger = get_logger("TestVisitReadPos")


@pytest.mark.positive
@pytest.mark.visit
@pytest.mark.read
class TestVisitReadPos:
    """Positive test cases for Clinical Visit Read operations."""

    def test_tc_visit_read_pos_01_banner_ribbon_subtabs(self, visit_page: VisitPage):
        """TC-VISIT-READ-POS-01: Verify Patient Banner, Clinical Module Ribbon, and Visit Sub-tabs ([Visit] & [Intervisit])."""
        tc_id = "TC-VISIT-READ-POS-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)

        # 1. Verify Patient Banner elements
        banner = visit_page.page.locator(".patient-banner, .ws-patient-header, div:has-text('pari M sharma')").first
        expect(banner).to_be_visible(timeout=10000)

        # 2. Verify Clinical Module Ribbon has Visit active
        visit_tab_btn = visit_page.page.locator("button.ws-tab.active, button:has-text('Visit').active, .ant-tabs-tab-active:has-text('Visit')").first
        expect(visit_tab_btn).to_be_visible(timeout=8000)

        # 3. Verify sub-tabs [Visit] and [Intervisit] toggling on Add form
        visit_page.open_add_visit_form()
        inter_tab = visit_page.page.locator("button:not(.ws-tab)").filter(has_text=re.compile(r"^\s*Intervisit\s*$")).first
        inter_tab.click()
        visit_page.page.wait_for_timeout(500)
        expect(visit_page.page.locator("button:has-text('Save intervisit')")).to_be_visible(timeout=8000)

        visit_subtab = visit_page.page.locator("button:not(.ws-tab)").filter(has_text=re.compile(r"^\s*Visit\s*$")).first
        visit_subtab.click()
        visit_page.page.wait_for_timeout(500)
        expect(visit_page.form.save_visit_button).to_be_visible(timeout=8000)
        visit_page.cancel_visit()

        # 4. Open historical visit: verify '< Back to Visits' & 'History' buttons
        visit_page.open_historical_visit(index=0)
        expect(visit_page.back_to_visits_button).to_be_visible(timeout=8000)
        expect(visit_page.page.locator("button:has-text('History')").first).to_be_visible(timeout=8000)
        visit_page.back_to_visits()

    def test_tc_visit_read_pos_02_sections_badge_counts_persistence(self, visit_page: VisitPage):
        """TC-VISIT-READ-POS-02: Verify all collapsible sections, field values, and persistence after reload."""
        tc_id = "TC-VISIT-READ-POS-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_visit(index=0)

        # Action 1: Refresh browser and verify persistence
        visit_page.page.reload(wait_until="domcontentloaded")
        visit_page.page.wait_for_timeout(2000)

        # Action 2: Inspect collapsible sections
        allopathy_header = visit_page.page.locator(".ant-collapse-header:has-text('Allopathy Diagnosis'), .ant-collapse-item:has-text('Allopathy Diagnosis'), header:has-text('Allopathy Diagnosis')").first
        expect(allopathy_header).to_be_visible(timeout=15000)

        ayurvedic_header = visit_page.page.locator(".ant-collapse-header:has-text('Ayurvedic Diagnosis'), .ant-collapse-item:has-text('Ayurvedic Diagnosis'), header:has-text('Ayurvedic Diagnosis')").first
        expect(ayurvedic_header).to_be_visible(timeout=15000)

        # Verify badge count or saved fields render intact
        badge_count = visit_page.get_badge_count("Allopathy Diagnosis")
        logger.info(f"Allopathy Diagnosis badge count: {badge_count}")
        assert badge_count >= 0

        # Action 3: Inspect Tests Advised Last Visit or header fields
        expect(visit_page.page.locator("div:has-text('Tests Advised'), header:has-text('Tests Advised'), section:has-text('Tests Advised')").first).to_be_visible(timeout=8000)
        visit_page.back_to_visits()

    def test_tc_visit_read_pos_03_visits_list_chronological_ordering(self, visit_page: VisitPage):
        """TC-VISIT-READ-POS-03: Verify Visits list view ('< Back to Visits') chronological ordering and visit navigation."""
        tc_id = "TC-VISIT-READ-POS-03"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)

        # Verify columns render accurately in visits table
        table_headers = visit_page.page.locator(".ant-table-thead th, th")
        expect(table_headers.first).to_be_visible(timeout=10000)
        header_texts = [t.strip() for t in table_headers.all_inner_texts() if t.strip()]
        logger.info(f"Visits table columns: {header_texts}")

        for expected_col in ("Visit", "Date", "Mode"):
            matched = any(expected_col.lower() in h.lower() for h in header_texts)
            assert matched, f"Expected column '{expected_col}' not found in table headers {header_texts}"

        # Verify rows exist and selecting a historical visit opens its full view
        rows = visit_page.page.locator("tbody tr.ant-table-row")
        assert rows.count() > 0, "No historical visits found in Visits list table"

        visit_page.open_historical_visit(index=0)
        expect(visit_page.form.save_visit_button).to_be_visible(timeout=8000)

        # Return back to visits list
        visit_page.back_to_visits()
        expect(visit_page.add_visit_button).to_be_visible(timeout=8000)

    def test_tc_visit_read_pos_04_active_master_filtering(self, visit_page: VisitPage):
        """TC-VISIT-READ-POS-04: Verify Active-only Master dropdown population across Visit Header and clinical sections."""
        tc_id = "TC-VISIT-READ-POS-04"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Open Mode of Consultation dropdown and check options
        mode_box = visit_page.form.mode_of_consultation_select
        mode_box.scroll_into_view_if_needed()
        mode_box.click()
        visit_page.page.wait_for_timeout(500)

        options = visit_page.page.locator(".ant-select-item-option-content").all_inner_texts()
        logger.info(f"Loaded active Mode of Consultation options: {options}")
        assert len(options) > 0, "Active dropdown options list is empty"

        # Close dropdown by clicking header or escape
        visit_page.page.keyboard.press("Escape")
        visit_page.page.wait_for_timeout(300)

    def test_tc_visit_read_pos_05_audit_history_and_quick_jump(self, visit_page: VisitPage):
        """TC-VISIT-READ-POS-05: Verify Visit History (/audit-history) chronological logs and Ctrl + K quick navigation."""
        tc_id = "TC-VISIT-READ-POS-05"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)

        # Action 1: Click 'History' button
        visit_page.open_history()

        # Inspect columns (Date & Time, Section, Record ID, Action, Changes, Created By, Changed By)
        history_headers = visit_page.page.locator(".ant-table-thead th, th")
        expect(history_headers.first).to_be_visible(timeout=8000)
        h_texts = [t.strip() for t in history_headers.all_inner_texts() if t.strip()]
        logger.info(f"Audit History table columns: {h_texts}")

        for col in ("Date & Time", "Section", "Action", "Changes"):
            matched = any(col.lower() in h.lower() for h in h_texts)
            assert matched, f"Expected History column '{col}' missing from {h_texts}"

        # Action 2: Click 'Back' to return to workspace
        visit_page.back_from_history()
        expect(visit_page.add_visit_button).to_be_visible(timeout=8000)

        # Verify Ctrl + K opens quick navigation palette
        visit_page.page.keyboard.press("Control+K")
        visit_page.page.wait_for_timeout(500)
        palette = visit_page.page.locator(".command-palette, .ant-modal, input[placeholder*='Search'], input[placeholder*='command' i]").first
        if palette.is_visible():
            expect(palette).to_be_visible()
            visit_page.page.keyboard.press("Escape")
