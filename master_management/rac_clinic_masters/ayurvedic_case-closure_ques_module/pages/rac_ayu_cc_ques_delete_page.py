"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires DELETE Page Object Model.
Implements 6 DELETE cases (TC-AYU-DEL-POS-01, TC-AYU-DEL-NEG-01, TC-CC-DEL-POS-01,
TC-CC-DEL-NEG-01, TC-QUES-DEL-POS-01, TC-QUES-DEL-NEG-01).
"""
import time
from playwright.sync_api import Page, expect

from .rac_ayu_cc_ques_base_page import RacAyuCcQuesBasePage
from ..rac_ayu_cc_ques_data import get_acq_delete_payload


class RacAyuCcQuesDeletePage(RacAyuCcQuesBasePage):
    """Coordinates all DELETE workflows under AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _delete_disposable_record(self, submodule: str, domain: str, base_name: str, is_code: bool = False) -> bool:
        """Creates a disposable record, deletes it with confirmation, and asserts count decrement."""
        ts = int(time.time()) % 100000
        target_name = f"{base_name}_{ts}"[:30]
        self.select_submodule(submodule, domain=domain)

        self.click_add_record()
        if is_code:
            self.fill_acq_modal(code_value=target_name, is_active=True)
        else:
            self.fill_acq_modal(primary_value=target_name, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        count_before = self.get_table_total_count()
        self.click_delete_on_row(target_text=target_name)
        self.confirm_delete()
        self.clear_table_search()

        count_after = self.get_table_total_count()
        assert count_after == count_before - 1, (
            f"[{submodule}] Expected count {count_before - 1} after delete, got {count_after}"
        )
        self.search_table(target_name)
        assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_name}')").count() == 0
        self.clear_table_search()
        return True

    def _verify_cancel_delete(self, submodule: str, domain: str, target_hint: str) -> bool:
        """Clicks Delete on active record then cancels, asserting count stays unchanged."""
        self.select_submodule(submodule, domain=domain)
        before_count = self.get_table_total_count()
        use_target = False
        if target_hint:
            self.search_table(target_hint)
            use_target = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_hint}')").count() > 0
            if not use_target:
                self.clear_table_search()

        dialog = self.click_delete_on_row(target_text=target_hint if use_target else None, use_search=False)
        expect(dialog).to_be_visible(timeout=5000)
        self.cancel_delete()
        self.clear_table_search()

        after_count = self.get_table_total_count()
        assert after_count == before_count, (
            f"[{submodule}] Expected count {before_count} unchanged after cancel, got {after_count}"
        )
        return True

    # ==================== AYURVEDIC DELETE ====================

    def delete_unlinked_ayurvedic_record(self, test_case_id: str) -> bool:
        """TC-AYU-DEL-POS-01: Delete unused Line of Treatment record."""
        data = get_acq_delete_payload(test_case_id)
        return self._delete_disposable_record("Line of Treatment", "AYURVEDIC", data["target_record"] or "QA_Temp_LOT")

    def verify_cancel_ayurvedic_deletion(self, test_case_id: str) -> bool:
        """TC-AYU-DEL-NEG-01: Cancel Delete confirmation on Line of Treatment."""
        data = get_acq_delete_payload(test_case_id)
        return self._verify_cancel_delete("Line of Treatment", "AYURVEDIC", data["target_record"])

    # ==================== CASE CLOSURE DELETE ====================

    def delete_unlinked_case_closure_record(self, test_case_id: str) -> bool:
        """TC-CC-DEL-POS-01: Delete unused standalone Case Closure record (Place of Death)."""
        data = get_acq_delete_payload(test_case_id)
        return self._delete_disposable_record("Place of Death", "CASE CLOSURE", data["target_record"] or "QA_Temp_CC")

    def verify_cancel_case_closure_deletion(self, test_case_id: str) -> bool:
        """TC-CC-DEL-NEG-01: Cancel Delete confirmation on Case Closure record."""
        data = get_acq_delete_payload(test_case_id)
        return self._verify_cancel_delete("Place of Death", "CASE CLOSURE", data["target_record"])

    # ==================== QUESTIONNAIRES DELETE ====================

    def delete_unlinked_questionnaire_and_mapping(self, test_case_id: str) -> bool:
        """TC-QUES-DEL-POS-01: Delete mapping (leaving Code intact), then delete unused Questionnaire Code."""
        ts = int(time.time()) % 100000
        q_code = f"QA-DEL-Q{ts}"
        self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=q_code, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            # Map Q code to active Disease & Symptom
            self.select_submodule("Questionnaire Disease Mapping", domain="QUESTIONNAIRES")
            map_before = self.get_table_total_count()
            self.click_add_record()
            self.fill_acq_modal(
                questionnaire_code=q_code,
                diseases=["active option"],
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            # Delete mapping and verify mapping removed without deleting Code
            self.click_delete_on_row(target_text=q_code)
            self.confirm_delete()
            self.clear_table_search()
            assert self.get_table_total_count() == map_before

            # Delete now-unlinked Questionnaire Code
            self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
            code_before = self.get_table_total_count()
            self.click_delete_on_row(target_text=q_code)
            self.confirm_delete()
            self.clear_table_search()
            assert self.get_table_total_count() == code_before - 1
            return True
        finally:
            self.cleanup_record("Questionnaire Disease Mapping", q_code, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Codes", q_code, domain="QUESTIONNAIRES")

    def verify_cancel_questionnaire_deletion(self, test_case_id: str) -> bool:
        """TC-QUES-DEL-NEG-01: Cancel Delete confirmation on active Questionnaire Code."""
        data = get_acq_delete_payload(test_case_id)
        return self._verify_cancel_delete("Questionnaire Codes", "QUESTIONNAIRES", data["target_record"])
