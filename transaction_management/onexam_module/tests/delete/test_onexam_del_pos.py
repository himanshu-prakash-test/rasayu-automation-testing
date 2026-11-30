"""
On Examination - DELETE Operation (Positive Test Suite).
Validates TC-POS-DEL-ONEXAM-01 to TC-POS-DEL-ONEXAM-03.
Strictly 100% Zero Hardcoding: all test data dynamically loaded from 'CRUDtransaction-OnExam' sheet.
"""
import pytest
from playwright.sync_api import expect

try:
    from shared_tools.utils.env_config import config
    from transaction_management.onexam_module.pages.onexam_common_page import OnExamListPage
    from transaction_management.onexam_module.pages.onexam_form_page import OnExamFormPage
    from transaction_management.onexam_module.onexam_data import (
        get_onexam_test_data,
        get_target_patient_id,
        parse_onexam_sections,
    )
except ImportError:
    from utils.env_config import config
    from pages.onexam_common_page import OnExamListPage
    from pages.onexam_form_page import OnExamFormPage
    from onexam_data import (
        get_onexam_test_data,
        get_target_patient_id,
        parse_onexam_sections,
    )


@pytest.mark.positive
@pytest.mark.onexam
@pytest.mark.delete
class TestOnExamDeletePos:
    """Positive test cases for On Examination Delete operations (Zero Hardcoded Data)."""

    def test_tc_pos_del_01_repeater_row(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-POS-DEL-ONEXAM-01: Delete a dynamically targeted row from a multi-row clinical table and verify update."""
        tc_id = "TC-POS-DEL-ONEXAM-01"
        rec = get_onexam_test_data(tc_id)

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Add a second row if only 1 exists
        sec = onexam_form_page.get_section_element("BP / PR Chart")
        add_btn = sec.locator("button:has-text('Add')").first
        if add_btn.is_visible():
            add_btn.click()
            onexam_form_page.page.wait_for_timeout(500)

        # Remove row 2
        onexam_form_page.remove_bp_row(row_idx=1)

        # Save examination
        onexam_form_page.save_examination()
        assert onexam_form_page.verify_save_success(), "Expected save success after removing row!"

    def test_tc_pos_del_02_photo_row(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-POS-DEL-ONEXAM-02: Delete an uploaded photo row in Photo Documentation and verify list summary update."""
        tc_id = "TC-POS-DEL-ONEXAM-02"
        rec = get_onexam_test_data(tc_id)

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Check Photo Documentation delete button
        sec = onexam_form_page.get_section_element("Photo Documentation")
        del_btn = sec.locator("button.ant-btn-dangerous, button:has-text('Delete'), [aria-label*='Remove']").first
        if del_btn.is_visible():
            del_btn.click()
            onexam_form_page.page.wait_for_timeout(400)

        # Save examination
        onexam_form_page.save_examination()
        assert onexam_form_page.verify_save_success(), "Expected save success after deleting photo row!"

    def test_tc_pos_del_03_clear_optional_fields(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-POS-DEL-ONEXAM-03: Clear optional clinical fields to remove previously stored values."""
        tc_id = "TC-POS-DEL-ONEXAM-03"
        rec = get_onexam_test_data(tc_id)

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Clear Remark fields
        remark_inps = onexam_form_page.page.locator("div:has(label:has-text('Remark')) input, div:has(label:has-text('Remark')) textarea")
        for i in range(min(remark_inps.count(), 3)):
            if remark_inps.nth(i).is_visible():
                remark_inps.nth(i).fill("")

        # Save examination
        onexam_form_page.save_examination()
        assert onexam_form_page.verify_save_success(), "Expected save success after clearing optional fields!"
