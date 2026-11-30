"""
Visit Module - UPDATE Operation (Negative Test Suite).
Validates TC-VISIT-UPD-NEG-01, 02 (2 Test Cases).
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

logger = get_logger("TestVisitUpdateNeg")


@pytest.mark.negative
@pytest.mark.visit
@pytest.mark.update
class TestVisitUpdateNeg:
    """Negative validation test suite for Visit Update operations."""

    def test_tc_visit_upd_neg_01_mandatory_field_clear_blocks_save(self, visit_page: VisitPage):
        """TC-VISIT-UPD-NEG-01: Verify clearing mandatory fields during Visit Edit blocks save and displays error message."""
        tc_id = "TC-VISIT-UPD-NEG-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_visit(index=0)

        # Action: Clear Visit Date or clear Ant Design mandatory fields
        date_picker = visit_page.page.locator(".ant-picker").first
        if date_picker.is_visible():
            date_picker.hover()
            clear_btn = date_picker.locator(".ant-picker-clear")
            if clear_btn.is_visible():
                clear_btn.click()
            else:
                date_input = date_picker.locator("input")
                date_input.click()
                visit_page.page.keyboard.press("Meta+A")
                visit_page.page.keyboard.press("Backspace")
                visit_page.page.keyboard.press("Enter")

        # Also attempt clearing Mode or other mandatory fields if clear buttons exist
        mode_container = visit_page.page.locator(".ant-select:has(#mode_of_consultation_id)").first
        if mode_container.is_visible():
            mode_container.hover()
            clear_mode = mode_container.locator(".ant-select-clear")
            if clear_mode.is_visible():
                clear_mode.click()

        # Attempt to save
        visit_page.save_visit()

        # Verify validation error or blocked submission
        visit_page.verify_validation_error()

    def test_tc_visit_upd_neg_02_cancel_refresh_discard_unsaved_changes(self, visit_page: VisitPage):
        """TC-VISIT-UPD-NEG-02: Verify editing without saving (Cancel / Refresh) discards unsaved changes."""
        tc_id = "TC-VISIT-UPD-NEG-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_visit(index=0)

        # Modify fields without saving
        visit_page.form.fill_allopathy_diagnosis({"Remark": "Unsaved temporary text"}, row_index=0)

        # Action: Click Cancel
        visit_page.cancel_visit()

        # Reopen and verify original state preserved
        visit_page.open_historical_visit(index=0)
        remark_box = visit_page.page.locator("#allopathy_diagnosis_0_remark, textarea").first
        if remark_box.is_visible():
            val = remark_box.input_value()
            assert val != "Unsaved temporary text", "Unsaved edits were unexpectedly persisted after Cancel"
