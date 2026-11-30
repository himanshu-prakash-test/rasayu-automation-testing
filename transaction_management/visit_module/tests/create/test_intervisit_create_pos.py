"""
Intervisit - CREATE Operation (Positive Test Suite).
Validates TC-CREATE-POS-INTERVISIT-01 to TC-CREATE-POS-INTERVISIT-03.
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

logger = get_logger("TestIntervisitCreatePos")


@pytest.mark.positive
@pytest.mark.visit
@pytest.mark.intervisit
@pytest.mark.create
class TestIntervisitCreatePos:
    """Positive test cases for Intervisit Create operations."""

    def test_tc_create_pos_intervisit_01_mandatory_fields_only(self, visit_page: VisitPage):
        """TC-CREATE-POS-INTERVISIT-01: Create Intervisit with only mandatory fields filled."""
        tc_id = "TC-CREATE-POS-INTERVISIT-01"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        header_data = sections.get("Visit Header", {})
        if isinstance(header_data, dict):
            visit_page.intervisit.fill_intervisit(header_data)

        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_save_success()

    def test_tc_create_pos_intervisit_02_full_form(self, visit_page: VisitPage):
        """TC-CREATE-POS-INTERVISIT-02: Create Intervisit with all Visit Header and Physician Comment fields filled."""
        tc_id = "TC-CREATE-POS-INTERVISIT-02"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        fields = {}
        for k, v in sections.items():
            if isinstance(v, dict):
                fields.update(v)
            elif isinstance(v, str):
                fields[k] = v

        visit_page.intervisit.fill_intervisit(fields)
        visit_page.intervisit.save_intervisit()
        visit_page.intervisit.verify_save_success()

    def test_tc_create_pos_intervisit_03_keyboard_shortcut_alt_s(self, visit_page: VisitPage):
        """TC-CREATE-POS-INTERVISIT-03: Save new Intervisit using keyboard shortcut (Alt + S)."""
        tc_id = "TC-CREATE-POS-INTERVISIT-03"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()
        visit_page.switch_subtab("Intervisit")

        fields = sections.get("Fields", {})
        if isinstance(fields, dict):
            visit_page.intervisit.fill_intervisit(fields)

        visit_page.intervisit.save_via_shortcut()
        visit_page.intervisit.verify_save_success()
