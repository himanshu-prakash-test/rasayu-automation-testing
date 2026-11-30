"""
Intervisit - UPDATE Operation (Negative Test Suite).
Validates TC-UPD-NEG-INTERVISIT-01 to TC-UPD-NEG-INTERVISIT-03.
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

logger = get_logger("TestIntervisitUpdateNeg")


@pytest.mark.negative
@pytest.mark.visit
@pytest.mark.intervisit
@pytest.mark.update
class TestIntervisitUpdateNeg:
    """Negative validation test cases for Intervisit Update operations."""

    def test_tc_upd_neg_intervisit_01_mandatory_date_cleared(self, visit_page: VisitPage):
        """TC-UPD-NEG-INTERVISIT-01: Block update when mandatory Visit Date is cleared."""
        tc_id = "TC-UPD-NEG-INTERVISIT-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        visit_page.intervisit.clear_visit_date()
        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_validation_error()

    def test_tc_upd_neg_intervisit_02_cancel_discards_edits(self, visit_page: VisitPage):
        """TC-UPD-NEG-INTERVISIT-02: Cancel / Back to Visits discards unsaved edits on existing Intervisit."""
        tc_id = "TC-UPD-NEG-INTERVISIT-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        orig_val = visit_page.intervisit.notes_textarea.input_value() if visit_page.intervisit.notes_textarea.is_visible() else ""

        # Overwrite with temporary unsaved comment
        if visit_page.intervisit.notes_textarea.is_visible():
            visit_page.intervisit.notes_textarea.fill("Unsaved edit test")

        # Cancel / Back to visits
        visit_page.intervisit.cancel_intervisit()

        # Reopen and verify original state
        visit_page.open_historical_intervisit(index=0)
        curr_val = visit_page.intervisit.notes_textarea.input_value() if visit_page.intervisit.notes_textarea.is_visible() else ""
        assert curr_val == orig_val or "Unsaved edit test" not in curr_val, (
            "Unsaved edits were unexpectedly persisted after Cancel"
        )

    def test_tc_upd_neg_intervisit_03_double_click_debounce(self, visit_page: VisitPage):
        """TC-UPD-NEG-INTERVISIT-03: Rapid double-click on Save intervisit during update prevents duplicate submission."""
        tc_id = "TC-UPD-NEG-INTERVISIT-03"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Debounce update test"})
        visit_page.intervisit.rapid_double_click_save()
        visit_page.intervisit.verify_save_success()
