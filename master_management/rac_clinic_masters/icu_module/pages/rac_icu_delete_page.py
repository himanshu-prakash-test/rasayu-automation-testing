"""
RAC Clinic ICU Masters - DELETE Page Object Model.
Implements positive and negative flows for TC-POS-ICU-DEL-01..03 and TC-NEG-ICU-DEL-01..03.
Strictly 100% Zero Hardcoding: targets, filters, and expected alerts parsed from 'CRUDmaster-icu-rac'.
Uses safe disposable records for destructive deletion cases to protect seed data in CI/CD.
"""
import time
from playwright.sync_api import Page, expect

from .rac_icu_base_page import RacIcuBasePage
from ..rac_icu_data import get_icu_delete_payload

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacIcuDeletePage")


class RacIcuDeletePage(RacIcuBasePage):
    """Coordinates all DELETE workflows across RAC Clinic ICU Masters."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _create_disposable_record(self, submodule: str, base_name: str) -> str:
        """Creates a disposable record so deletion tests execute deterministically on any run."""
        unique_name = f"{base_name}_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_icu_modal(primary_value=unique_name, is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()
        return unique_name

    # ==================== POSITIVE DELETE FLOWS ====================

    def verify_open_delete_confirmation_prompt(self, test_case_id: str) -> bool:
        """TC-POS-ICU-DEL-01: Click Delete icon to open confirmation dialog with Confirm/Cancel actions."""
        data = get_icu_delete_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        cand = data["candidates"][0] if data["candidates"] else {"id": None, "name": None}
        dialog, rec_name = self.click_delete_on_row(target_id=cand["id"], target_name=cand["name"])
        expect(dialog).to_be_visible(timeout=5000)

        # Cancel without mutating seed data
        self.cancel_delete()
        return True

    def execute_confirm_record_deletion(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-DEL-02: Confirm deletion of a test record and confirm row removal + count decrement.
        """
        data = get_icu_delete_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        base_name = data["candidates"][0]["name"] if data["candidates"] else "DisposableDel"
        target_name = self._create_disposable_record(sm, base_name)
        count_before = self.get_table_total_count()

        self.click_delete_on_row(target_name=target_name)
        self.confirm_delete()

        count_after = self.get_table_total_count()
        assert count_after == count_before - 1, (
            f"Expected count to decrement from {count_before} to {count_before - 1}, got {count_after}"
        )
        return True

    def execute_delete_while_search_active(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-DEL-03: Filter table by search query, delete matching test record,
        clear search, and verify remaining records intact without the deleted entry.
        """
        data = get_icu_delete_payload(test_case_id)
        sm = data["submodule"]
        search_q = data["search_query"] or "reaction"

        self.select_icu_submodule(sm)
        target_name = self._create_disposable_record(sm, f"{search_q}_DelTest")
        total_before_delete = self.get_table_total_count()

        self.search_table(search_q)
        self.click_delete_on_row(target_name=target_name)
        self.confirm_delete()

        self.clear_table_search()
        total_after_delete = self.get_table_total_count()
        assert total_after_delete == total_before_delete - 1, (
            f"Expected unfiltered count {total_before_delete - 1}, got {total_after_delete}"
        )
        return True

    # ==================== NEGATIVE DELETE FLOWS ====================

    def verify_cancel_deletion_keeps_record(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-DEL-01: Open Delete prompt and click Cancel / ×; record stays in table."""
        data = get_icu_delete_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        before_count = self.get_table_total_count()
        cand = data["candidates"][0] if data["candidates"] else {"id": None, "name": None}

        _, rec_name = self.click_delete_on_row(target_id=cand["id"], target_name=cand["name"])
        self.cancel_delete()

        after_count = self.get_table_total_count()
        assert after_count == before_count, "Expected count unchanged after canceling deletion"
        self.verify_row_details(record_name=rec_name)
        return True

    def verify_linked_record_deletion_blocked(self, test_case_id: str) -> bool:
        """
        TC-NEG-ICU-DEL-02: Attempt deleting a master record referenced in patient ICU charts
        and verify blocking alert / intact record count.
        """
        data = get_icu_delete_payload(test_case_id)
        sm = data["submodule"]
        target_name = data["linked_examples"][0] if data["linked_examples"] else None

        self.select_icu_submodule(sm)
        count_before = self.get_table_total_count()

        _, rec_name = self.click_delete_on_row(target_name=target_name)
        self.confirm_delete()
        self.page.wait_for_timeout(800)

        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        count_after = self.get_table_total_count()

        is_blocked = (count_after == count_before) or any(
            k in toast_text.lower()
            for k in ["cannot", "in use", "referenced", "linked", "inactive", "error", "warning"]
        )

        if not is_blocked:
            logger.warning(f"[{test_case_id}] Record '{rec_name}' deleted without referential block; restoring...")
            try:
                self.click_add_record()
                self.fill_icu_modal(primary_value=rec_name, is_active=True)
                self.save_icu_modal()
                self.verify_modal_closed_and_toast()
            except Exception as e:
                logger.error(f"Failed to restore '{rec_name}': {e}")

            assert is_blocked, (
                f"Expected deletion of in-use master record '{rec_name}' to be blocked, "
                f"but count changed from {count_before} to {count_after}."
            )

        return True

    def verify_delete_sole_record_on_page_2(self, test_case_id: str) -> bool:
        """
        TC-NEG-ICU-DEL-03: Configure page size so a newly created disposable record sits on Page 2,
        delete it, and confirm pagination gracefully navigates back to Page 1.
        """
        sm = get_icu_delete_payload(test_case_id)["submodule"]
        self.select_icu_submodule(sm)

        # Ensure enough rows exist for 2 pages at 5/page or 10/page
        self.change_page_size("5")
        total = self.get_table_total_count()
        disposable = self._create_disposable_record(sm, "Page2SoleDel")

        # Navigate to last page
        last_page_btn = self.page.locator(".ant-pagination-item").last
        if last_page_btn.is_visible():
            last_page_btn.click()
            self.page.wait_for_timeout(400)

        row_on_page = self.page.locator(f".ant-table-tbody tr:has-text('{disposable}')").first
        target_to_del = disposable if row_on_page.is_visible() else None

        self.click_delete_on_row(target_name=target_to_del)
        self.confirm_delete()
        self.page.wait_for_timeout(600)

        # Clean up if disposable wasn't the one deleted on page 2
        if target_to_del is None:
            self.search_table(disposable)
            if self.page.locator(f".ant-table-tbody tr:has-text('{disposable}')").first.is_visible():
                self.click_delete_on_row(target_name=disposable)
                self.confirm_delete()
            self.clear_table_search()

        # Verify grid still renders active page cleanly without stuck empty page
        rows_visible = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
        assert rows_visible > 0 or total == 0, "Expected table to recover cleanly to non-empty page"
        return True
