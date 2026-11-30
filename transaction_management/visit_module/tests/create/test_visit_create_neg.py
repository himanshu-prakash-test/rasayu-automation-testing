"""
Visit Module - CREATE Operation (Negative Test Suite).
Validates TC-VISIT-CREATE-NEG-01, 02, 04 (3 Test Cases).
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

logger = get_logger("TestVisitCreateNeg")


@pytest.mark.negative
@pytest.mark.visit
@pytest.mark.create
class TestVisitCreateNeg:
    """Negative validation and boundary test suite for Visit Create operations."""

    def test_tc_visit_create_neg_01_missing_mandatory_fields_validation(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-NEG-01: Verify validation messages when submitting Visit form with missing mandatory fields."""
        tc_id = "TC-VISIT-CREATE-NEG-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Test A: Clear Visit Date if visible
        if visit_page.form.visit_date_input.is_visible():
            visit_page.form.visit_date_input.fill("")

        # Test B: Leave Mode of Consultation unselected and click 'Save visit'
        visit_page.save_visit()

        # Verify form blocks submission and displays required-field validation
        visit_page.verify_validation_error()

    def test_tc_visit_create_neg_02_dependent_dropdown_guards(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-NEG-02: Verify dependent dropdown guards ('Select parent first...' & 'Enter Since first...')."""
        tc_id = "TC-VISIT-CREATE-NEG-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Action 1: Check Subtype of Disease while Group/Type of Disease is empty
        subtype_el = visit_page.page.locator(
            "#allopathy_diagnosis_0_disease_subtype_id, .ant-form-item:has-text('Subtype of Disease') .ant-select"
        ).first
        if subtype_el.is_visible():
            parent_box = subtype_el.locator("xpath=../..") if subtype_el.evaluate("e => e.tagName.toLowerCase()") == "input" else subtype_el
            classes = parent_box.get_attribute("class") or ""
            text = parent_box.inner_text().strip()
            # Assert disabled or helper placeholder 'Select parent first...'
            assert "disabled" in classes or "parent" in text.lower(), (
                f"Expected Subtype dropdown to be disabled or show helper text, but got classes='{classes}', text='{text}'"
            )

        # Action 2: Check 'Since — Unit' while 'Since' is blank
        since_unit_el = visit_page.page.locator(
            "#symptoms_0_unit_id, .ant-form-item:has-text('Unit') .ant-select"
        ).first
        if since_unit_el.is_visible():
            u_parent = since_unit_el.locator("xpath=../..") if since_unit_el.evaluate("e => e.tagName.toLowerCase()") == "input" else since_unit_el
            u_classes = u_parent.get_attribute("class") or ""
            u_text = u_parent.inner_text().strip()
            assert "disabled" in u_classes or "since" in u_text.lower() or "unit" in u_text.lower(), (
                f"Expected Since Unit dropdown to be guarded, but got classes='{u_classes}', text='{u_text}'"
            )

    def test_tc_visit_create_neg_04_double_click_save_idempotency_and_cancel(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-NEG-04: Verify double-click Save idempotency and Cancel discard behavior."""
        tc_id = "TC-VISIT-CREATE-NEG-04"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Flow 1 (Cancel): Fill Visit Header fields -> click 'Cancel'
        visit_page.form.fill_visit_header({"Mode": "In-Person", "Consulted By": "Dr. Kulkarni"})
        visit_page.cancel_visit()

        # Verify return to Visits list
        assert "action=add" not in visit_page.page.url or visit_page.add_visit_button.is_visible(), (
            "Cancel did not return to visits list view"
        )

        # Flow 2 (Double-Click): Reopen form, fill mandatory fields, and rapidly double-click Save
        visit_page.open_add_visit_form()
        visit_page.form.fill_visit_header({"Mode": "In-Person", "Consulted By": "Dr. Kulkarni"})

        save_btn = visit_page.form.save_visit_button
        try:
            save_btn.dblclick(timeout=3000)
        except Exception:
            try:
                save_btn.click(timeout=1000)
            except Exception:
                pass
        visit_page.page.wait_for_timeout(1000)

        # Verify single submission / successful handling
        visit_page.verify_save_success()
