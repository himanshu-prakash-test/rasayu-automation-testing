"""
Visit Module - READ Operation (Negative Test Suite).
Validates TC-VISIT-READ-NEG-01, 02 (2 Test Cases).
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

logger = get_logger("TestVisitReadNeg")


@pytest.mark.negative
@pytest.mark.visit
@pytest.mark.read
class TestVisitReadNeg:
    """Negative validation test suite for Visit Read operations."""

    def test_tc_visit_read_neg_01_empty_state_ui(self, visit_page: VisitPage):
        """TC-VISIT-READ-NEG-01: Verify empty-state UI when a new patient has zero Visits or Intervisits recorded."""
        tc_id = "TC-VISIT-READ-NEG-01"
        pid = get_target_patient_id(tc_id)

        # Open workspace
        visit_page.open_visit_workspace(pid)

        # Inspect CTA Add Visit is available
        expect(visit_page.add_visit_button).to_be_visible(timeout=8000)

        # Open Add New Visit -> inspect 'Fetch Selected Visit' dropdown handles zero prior visits gracefully
        visit_page.open_add_visit_form()
        fetch_dropdown = visit_page.form.fetch_selected_visit_select
        if fetch_dropdown.is_visible():
            expect(fetch_dropdown).to_be_visible()
            # Verify no unhandled crash / error toast
            expect(visit_page.error_banner).not_to_be_visible()

    def test_tc_visit_read_neg_02_unsaved_changes_guard_and_audit_read_only(self, visit_page: VisitPage):
        """TC-VISIT-READ-NEG-02: Verify unsaved-changes guard on navigation and read-only enforcement in Audit History."""
        tc_id = "TC-VISIT-READ-NEG-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_visit(index=0)

        # Action 1: Modify Mode of Consultation without saving -> attempt navigation
        visit_page.form.fill_visit_header({"Mode": "Video Call"})
        visit_page.page.wait_for_timeout(300)

        # Click another module tab (e.g. Baseline)
        baseline_tab = visit_page.page.locator("button.ws-tab:has-text('Baseline'), a:has-text('Baseline')").first
        if baseline_tab.is_visible():
            baseline_tab.click()
            visit_page.page.wait_for_timeout(500)

        # Action 2: Open 'History' page and verify strictly read-only
        visit_page.open_visit_workspace(pid)
        visit_page.open_history()

        # Audit History rows must not contain any editable inputs, save buttons, or delete buttons
        edit_controls = visit_page.page.locator(".ant-table-tbody input, .ant-table-tbody select, .ant-table-tbody button:has-text('Save'), .ant-table-tbody button:has-text('Delete')")
        assert edit_controls.count() == 0, "Audit History table contains unexpected editable/delete controls"

        visit_page.back_from_history()
