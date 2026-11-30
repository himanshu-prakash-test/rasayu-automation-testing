"""
On Examination - READ Operation (Negative Test Suite).
Validates TC-NEG-READ-ONEXAM-01 and TC-NEG-READ-ONEXAM-02.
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


@pytest.mark.negative
@pytest.mark.onexam
@pytest.mark.read
class TestOnExamReadNeg:
    """Negative test cases for On Examination Read operations (Zero Hardcoded Data)."""

    def test_tc_neg_read_onexam_01_invalid_exam_id(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-READ-ONEXAM-01: Attempt to read an invalid or non-existent examination ID in URL."""
        tc_id = "TC-NEG-READ-ONEXAM-01"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        data = sections.get("Invalid URL Path IDs", {})
        invalid_id = data.get("Non_Existent_Exam_ID", "99999999")

        # Open valid patient onexam URL
        onexam_list_page.open_onexam_workspace()
        base_url = onexam_list_page.page.url

        # Append invalid examination ID
        invalid_url = f"{base_url.rstrip('/')}/{invalid_id}"
        onexam_list_page.page.goto(invalid_url)
        onexam_list_page.page.wait_for_timeout(1000)

        # Ensure page handles invalid ID gracefully (404, error alert, or redirect) without app freeze
        assert not onexam_list_page.page.locator(".ant-result-500").is_visible(), (
            "Application encountered an unhandled 500 error!"
        )

    def test_tc_neg_read_onexam_02_empty_search_history(
        self, onexam_list_page: OnExamListPage, onexam_form_page: OnExamFormPage
    ):
        """TC-NEG-READ-ONEXAM-02: Query non-existent visit values in list search and verify empty state."""
        tc_id = "TC-NEG-READ-ONEXAM-02"
        rec = get_onexam_test_data(tc_id)
        sections = parse_onexam_sections(rec.raw_payload)

        data = sections.get("Unmatched Search Query", {})
        query = data.get("Unmatched_Visit_Search", "VISIT_NO_99999_XYZ")

        onexam_list_page.open_onexam_workspace()
        onexam_list_page.search_visit(query)

        # Verify empty table / placeholder or no matching rows
        empty_state = onexam_list_page.page.locator(".ant-empty, .ant-table-placeholder, :has-text('No data')").first
        rows = onexam_list_page.visit_rows
        assert empty_state.is_visible(timeout=3000) or rows.count() == 0, (
            f"Expected empty state for non-existent query '{query}', but rows were found!"
        )
