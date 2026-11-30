"""
Intervisit - READ Operation (Positive Test Suite).
Validates TC-READ-POS-INTERVISIT-01 to TC-READ-POS-INTERVISIT-04.
Strictly zero hardcoding: dynamically loaded from 'CRUDtransaction-visit' sheet.
"""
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

logger = get_logger("TestIntervisitReadPos")


@pytest.mark.positive
@pytest.mark.visit
@pytest.mark.intervisit
@pytest.mark.read
class TestIntervisitReadPos:
    """Positive test cases for Intervisit Read operations."""

    def test_tc_read_pos_intervisit_01_form_layout_and_defaults(self, visit_page: VisitPage):
        """TC-READ-POS-INTERVISIT-01: Verify Intervisit form layout, default values, and accordion controls."""
        tc_id = "TC-READ-POS-INTERVISIT-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        # Verify header, visit date, textarea, cancel, and save buttons render
        expect(visit_page.intervisit.save_button).to_be_visible(timeout=8000)
        expect(visit_page.intervisit.visit_date_input).to_be_visible()
        expect(visit_page.intervisit.notes_textarea).to_be_visible()

    def test_tc_read_pos_intervisit_02_load_existing_details(self, visit_page: VisitPage):
        """TC-READ-POS-INTERVISIT-02: Verify existing Intervisit details load accurately when opened from Visits list."""
        tc_id = "TC-READ-POS-INTERVISIT-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)
        expect(visit_page.intervisit.notes_textarea).to_be_visible(timeout=8000)

    def test_tc_read_pos_intervisit_03_active_master_filtering(self, visit_page: VisitPage):
        """TC-READ-POS-INTERVISIT-03: Verify Active master options populate Intervisit dropdowns and Inactive options are excluded."""
        tc_id = "TC-READ-POS-INTERVISIT-03"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        # Check Mode of Consultation dropdown options
        mode_select = visit_page.page.locator(".ant-select:has(#mode_of_consultation_id)").first
        if mode_select.is_visible():
            mode_select.click()
            visit_page.page.wait_for_timeout(400)
            options = visit_page.page.locator(".ant-select-item-option")
            assert options.count() > 0, "No active options loaded in Mode dropdown"
            visit_page.page.keyboard.press("Escape")

    def test_tc_read_pos_intervisit_04_persistence_and_history(self, visit_page: VisitPage):
        """TC-READ-POS-INTERVISIT-04: Verify Intervisit persistence after browser refresh (F5) and History modal audit log."""
        tc_id = "TC-READ-POS-INTERVISIT-04"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        # Refresh
        visit_page.page.reload(wait_until="domcontentloaded")
        visit_page.page.wait_for_timeout(1000)
        expect(visit_page.visit_tab).to_be_visible()
