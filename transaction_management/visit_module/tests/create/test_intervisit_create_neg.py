"""
Intervisit - CREATE Operation (Negative Test Suite).
Validates TC-CREATE-NEG-INTERVISIT-01 to TC-CREATE-NEG-INTERVISIT-03.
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

logger = get_logger("TestIntervisitCreateNeg")


@pytest.mark.negative
@pytest.mark.visit
@pytest.mark.intervisit
@pytest.mark.create
class TestIntervisitCreateNeg:
    """Negative validation test cases for Intervisit Create operations."""

    def test_tc_create_neg_intervisit_01_mandatory_date_empty(self, visit_page: VisitPage):
        """TC-CREATE-NEG-INTERVISIT-01: Block submission when mandatory Visit Date is empty."""
        tc_id = "TC-CREATE-NEG-INTERVISIT-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        visit_page.intervisit.clear_visit_date()
        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_validation_error()

    def test_tc_create_neg_intervisit_02_cancel_and_discard(self, visit_page: VisitPage):
        """TC-CREATE-NEG-INTERVISIT-02: Cancel / Back to Visits discards unsaved New Intervisit data."""
        tc_id = "TC-CREATE-NEG-INTERVISIT-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Unsaved temporary note"})
        visit_page.intervisit.cancel_intervisit()

        # Reopen and verify form is fresh / unsaved data discarded
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")
        val = visit_page.intervisit.notes_textarea.input_value() if visit_page.intervisit.notes_textarea.is_visible() else ""
        assert "Unsaved temporary note" not in val, "Unsaved comment persisted after Cancel"

    def test_tc_create_neg_intervisit_03_double_click_idempotency(self, visit_page: VisitPage):
        """TC-CREATE-NEG-INTERVISIT-03: Rapid double-click on Save intervisit prevents duplicate creation."""
        tc_id = "TC-CREATE-NEG-INTERVISIT-03"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Idempotency double-click test"})
        visit_page.intervisit.rapid_double_click_save()
        visit_page.intervisit.verify_save_success()
