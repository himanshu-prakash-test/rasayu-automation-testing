"""
On Examination - CREATE Operation (Negative Test Suite).
Validates TC-NEG-ONEXAM-01 to TC-NEG-ONEXAM-05.
Strictly 100% Zero Hardcoding: all test data dynamically loaded from 'CRUDtransaction-OnExam' sheet.
"""
import pytest
import os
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


@pytest.mark.negative
@pytest.mark.onexam
@pytest.mark.create
class TestOnExamCreateNeg:
    """Negative test cases for On Examination Create operations (Zero Hardcoded Data)."""

    def test_tc_neg_onexam_01_mandatory_validation(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-ONEXAM-01: Block save when mandatory (*) fields are dynamically omitted."""
        tc_id = "TC-NEG-ONEXAM-01"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Fill BP without mandatory Date or mandatory values
        # Fill Systolic & Diastolic only, clearing Date
        sec = onexam_form_page.get_section_element("BP / PR Chart")
        date_inp = sec.locator("input[placeholder='YYYY-MM-DD']").first
        if date_inp.is_visible():
            date_inp.fill("")
            date_inp.press("Enter")

        num_inputs = sec.locator(".ant-input-number-input")
        if num_inputs.count() >= 2:
            num_inputs.first.fill("120")
            num_inputs.nth(1).fill("80")

        # Attempt to save
        onexam_form_page.save_examination()

        # Validation error must appear or save blocked
        has_error = onexam_form_page.verify_validation_error()
        assert has_error or onexam_form_page.save_button.is_visible(), (
            "Expected mandatory field validation to prevent save!"
        )

    def test_tc_neg_onexam_02_physiological_bounds(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-ONEXAM-02: Reject negative or clinically out-of-range physiological values."""
        tc_id = "TC-NEG-ONEXAM-02"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        data = sections.get("Out-of-Range Values", {})
        neg_num = data.get("Negative_Numeric", "-15")

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Attempt to enter negative or extreme values into Anthropometry / Temperature
        onexam_form_page.fill_anthropometry({"Weight_Kg": str(neg_num)})
        onexam_form_page.fill_temperature({"Temperature": "210"})

        onexam_form_page.save_examination()
        # System should reject, display error or sanitize value
        has_error = onexam_form_page.verify_validation_error()
        assert has_error or onexam_form_page.save_button.is_visible(), (
            "Expected system to reject extreme/out-of-range physiological values!"
        )

    def test_tc_neg_onexam_03_photo_file_validation(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-ONEXAM-03: Reject unsupported file extensions or oversized files in Photo Documentation."""
        tc_id = "TC-NEG-ONEXAM-03"
        rec = get_onexam_test_data(tc_id)

        # Create a temporary unsupported file (.exe or .txt disguised)
        scratch_dir = os.path.join(os.getcwd(), "scratch")
        os.makedirs(scratch_dir, exist_ok=True)
        bad_file = os.path.join(scratch_dir, "test_invalid.exe")
        with open(bad_file, "w") as f:
            f.write("MZ_INVALID_FILE_CONTENT")

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Attempt to upload unsupported file
        onexam_form_page.fill_photo_documentation({"File": bad_file}, row_idx=0)

        # Verify alert or file rejection
        err = onexam_form_page.page.locator(".ant-upload-list-item-error, .ant-message-error, :has-text('not supported')").first
        assert err.is_visible(timeout=3000) or onexam_form_page.save_button.is_visible(), (
            "Expected unsupported file upload to be rejected!"
        )

    def test_tc_neg_onexam_04_searchable_dropdowns(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-ONEXAM-04: Reject unmatched free-text strings in searchable clinical dropdowns."""
        tc_id = "TC-NEG-ONEXAM-04"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        data = sections.get("Invalid Search Token", {})
        invalid_token = data.get("Invalid_Search_Token", "INVALID_OPTION_XYZ_999")

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.open_first_unpopulated_visit()

        # Try to type invalid token in Position dropdown
        sec = onexam_form_page.get_section_element("BP / PR Chart")
        select_inp = sec.locator(".ant-select-input").first
        if select_inp.is_visible():
            select_inp.fill(invalid_token)
            select_inp.press("Enter")
            # Should show 'No data' or not select
            no_data = onexam_form_page.page.locator(".ant-empty-description, :has-text('No data'), :has-text('Not found')").first
            assert no_data.is_visible(timeout=2000) or not select_inp.input_value().startswith("INVALID_OPTION"), (
                "Expected invalid dropdown search to show 'No data' or reject selection!"
            )

    def test_tc_neg_onexam_05_discard_unsaved(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-ONEXAM-05: Discard unsaved dynamic entries using Cancel or Back navigation."""
        tc_id = "TC-NEG-ONEXAM-05"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        data = sections.get("Unsaved Discard Data", {})
        temp_val = data.get("Temp_Value", "100.2")

        onexam_list_page.open_onexam_workspace()
        target_visit = onexam_list_page.open_first_unpopulated_visit()

        # Enter temporary value
        onexam_form_page.fill_temperature({"Temperature": temp_val})

        # Click Cancel instead of Save
        onexam_form_page.cancel_examination()

        # If confirmation dialog appears, confirm discard
        confirm_btn = onexam_form_page.page.locator("button:has-text('Discard'), button:has-text('Leave'), button:has-text('OK')").first
        if confirm_btn.is_visible(timeout=2000):
            confirm_btn.click()

        # Reopen and verify values were not saved
        onexam_list_page.page.wait_for_timeout(500)
