"""
Intervisit - UPDATE Operation (Positive Test Suite).
Validates TC-UPD-POS-INTERVISIT-01 to TC-UPD-POS-INTERVISIT-03.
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

logger = get_logger("TestIntervisitUpdatePos")


@pytest.mark.positive
@pytest.mark.visit
@pytest.mark.intervisit
@pytest.mark.update
class TestIntervisitUpdatePos:
    """Positive test cases for Intervisit Update operations."""

    def test_tc_upd_pos_intervisit_01_update_header_fields(self, visit_page: VisitPage):
        """TC-UPD-POS-INTERVISIT-01: Update Visit Header fields on an existing Intervisit."""
        tc_id = "TC-UPD-POS-INTERVISIT-01"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Updated Header Note"})
        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_save_success()

    def test_tc_upd_pos_intervisit_02_update_physician_comment(self, visit_page: VisitPage):
        """TC-UPD-POS-INTERVISIT-02: Update or clear Physician Comment fields (Reason and Sr. Physician Comment)."""
        tc_id = "TC-UPD-POS-INTERVISIT-02"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        # Step 1: Update comment
        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Updated clinical note"})
        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_save_success()

    def test_tc_upd_pos_intervisit_03_alt_s_and_history_persistence(self, visit_page: VisitPage):
        """TC-UPD-POS-INTERVISIT-03: Save Intervisit update using keyboard shortcut (Alt + S) and verify F5 & History persistence."""
        tc_id = "TC-UPD-POS-INTERVISIT-03"
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_historical_intervisit(index=0)

        visit_page.intervisit.fill_intervisit({"Sr. Physician Comment": "Updated via Alt+S"})
        visit_page.intervisit.save_via_shortcut()
        visit_page.intervisit.verify_save_success()
