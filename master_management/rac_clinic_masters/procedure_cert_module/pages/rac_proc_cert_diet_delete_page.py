"""
RAC Clinic Masters - Procedure, Certificates & Diet DELETE Page Object Model.
Implements 6 DELETE cases (TC-PROC-DEL-POS-01, TC-PROC-DEL-NEG-01, TC-DIET-DEL-POS-01,
TC-DIET-DEL-NEG-01, TC-CERT-DEL-POS-01, TC-CERT-DEL-NEG-01) cleanly using shared helpers.
"""
import time
from playwright.sync_api import Page, expect

from .rac_proc_cert_diet_base_page import RacProcCertDietBasePage
from ..rac_proc_cert_diet_data import get_pcd_delete_payload


class RacProcCertDietDeletePage(RacProcCertDietBasePage):
    """Coordinates all DELETE operations across PROCEDURE, CERTIFICATES, and DIET."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _delete_disposable_record(self, submodule: str, base_name: str, with_code: bool = False) -> bool:
        """Creates a disposable record, deletes it with confirmation, and asserts count decrement."""
        ts = int(time.time()) % 100000
        target_name = f"{base_name}_{ts}"
        self.select_submodule(submodule)

        self.click_add_record()
        self.fill_pcd_modal(
            primary_value=target_name,
            code_value=f"QA_DEL_{ts}" if with_code else None,
            is_active=True,
        )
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

    def _verify_cancel_delete(self, submodule: str, target_hint: str) -> bool:
        """Clicks Delete on an active record then cancels, asserting count stays unchanged."""
        self.select_submodule(submodule)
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
            f"[{submodule}] Expected count {before_count} unchanged after cancel delete, got {after_count}"
        )
        return True

    # ==================== PROCEDURE DELETE ====================

    def delete_unlinked_procedure_record(self, test_case_id: str) -> bool:
        """TC-PROC-DEL-POS-01: Delete unlinked disposable Procedure master (Frequency)."""
        data = get_pcd_delete_payload(test_case_id)
        return self._delete_disposable_record("Frequency", data["target_record"] or "QA_Temp_Procedure_Delete")

    def verify_cancel_procedure_deletion(self, test_case_id: str) -> bool:
        """TC-PROC-DEL-NEG-01: Cancel Delete prompt on Procedure master (Frequency)."""
        data = get_pcd_delete_payload(test_case_id)
        return self._verify_cancel_delete("Frequency", data["target_record"])

    # ==================== DIET DELETE ====================

    def delete_unlinked_diet_language_or_mapping(self, test_case_id: str) -> bool:
        """TC-DIET-DEL-POS-01: Delete unused disposable Language Master record."""
        data = get_pcd_delete_payload(test_case_id)
        return self._delete_disposable_record("Language Master", data["target_record"] or "QA_Temp_Language_Delete")

    def verify_cancel_diet_deletion(self, test_case_id: str) -> bool:
        """TC-DIET-DEL-NEG-01: Cancel Delete prompt on active Diet Language Master record."""
        data = get_pcd_delete_payload(test_case_id)
        return self._verify_cancel_delete("Language Master", data["target_record"])

    # ==================== CERTIFICATES DELETE ====================

    def delete_unlinked_certificate_type(self, test_case_id: str) -> bool:
        """TC-CERT-DEL-POS-01: Delete unused disposable Certificate Type record."""
        data = get_pcd_delete_payload(test_case_id)
        return self._delete_disposable_record(
            "Certificate Types",
            data["target_record"] or "QA_Temp_Cert_Type_Delete",
            with_code=True,
        )

    def verify_cancel_certificate_deletion(self, test_case_id: str) -> bool:
        """TC-CERT-DEL-NEG-01: Cancel Delete prompt on active Certificate Type record."""
        data = get_pcd_delete_payload(test_case_id)
        return self._verify_cancel_delete("Certificate Types", data["target_record"])
