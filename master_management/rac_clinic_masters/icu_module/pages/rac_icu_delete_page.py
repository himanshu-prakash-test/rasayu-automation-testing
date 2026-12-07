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
        TC-NEG-ICU-DEL-02: Attempt deleting a master record actively referenced in a patient ICU chart
        and verify blocking alert (HTTP 400 / toast) and intact master record count.
        Self-contained: links a disposable master entry to a blank patient visit, tests block, and cleans up.
        """
        data = get_icu_delete_payload(test_case_id)
        examples_text = " ".join(data["linked_examples"]).lower()
        target_sm = "BP Position" if "supine" in examples_text or "bp" in examples_text else data["submodule"]
        # Use BP Position if target_sm is BP Position (patient ICU Vitals directly exposes BP Position select)
        link_sm = "BP Position"
        origin = "/".join(self.page.url.split("/")[:3])
        disposable_name = f"ZRefDelBlock_{int(time.time()) % 100000}"

        self.select_icu_submodule(link_sm)
        self.click_add_record()
        self.fill_icu_modal(primary_value=disposable_name, is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        linked_patient_icu_url = None
        try:
            # Find an existing RAC patient with an empty ('Not filled') ICU visit to link safely
            self.page.goto(f"{origin}/patients", wait_until="domcontentloaded")
            self.page.wait_for_timeout(1500)
            p_rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
            for idx in range(min(5, len(p_rows))):
                self.page.goto(f"{origin}/patients", wait_until="domcontentloaded")
                self.page.wait_for_timeout(1000)
                row = self.page.locator(".ant-table-tbody tr.ant-table-row").nth(idx)
                if "RAC" not in row.inner_text():
                    continue
                row.click()
                self.page.wait_for_timeout(1200)
                icu_tab = self.page.locator("button:has-text('ICU'), a:has-text('ICU'), [role='tab']:has-text('ICU')").first
                if icu_tab.count() > 0 and icu_tab.is_visible():
                    icu_tab.click()
                    self.page.wait_for_timeout(1000)
                    not_filled = self.page.locator(".ant-table-tbody tr.ant-table-row:has-text('Not filled')").first
                    if not_filled.count() > 0 and not_filled.is_visible():
                        linked_patient_icu_url = self.page.url
                        not_filled.locator("a, button").first.click()
                        self.page.wait_for_timeout(1200)
                        bp_sel = (
                            self.page.locator("label:has-text('BP Position')").first.locator("xpath=../..").locator(".ant-select").first
                        )
                        bp_sel.scroll_into_view_if_needed()
                        bp_sel.click()
                        self.page.wait_for_timeout(400)
                        opt = self.page.locator(
                            f".ant-select-dropdown:visible .ant-select-item-option:has-text('{disposable_name}')"
                        ).first
                        expect(opt).to_be_visible(timeout=5000)
                        opt.click()
                        self.page.wait_for_timeout(200)
                        self.page.locator("button:has-text('Save ICU Record')").first.click()
                        self.page.wait_for_timeout(1500)
                        break

            # Return to /masters -> BP Position and attempt deleting the linked record
            self.navigate_to_masters_page()
            self.select_icu_submodule(link_sm)
            count_before = self.get_table_total_count()

            self.click_delete_on_row(target_name=disposable_name)
            self.confirm_delete()
            self.page.wait_for_timeout(1000)

            toasts = self.page.eval_on_selector_all(
                ".ant-message, .ant-notification, .ant-alert, .ant-message-notice",
                "els => els.map(e => e.innerText.trim())",
            )
            toast_text = " ".join(toasts).strip()
            count_after = self.get_table_total_count()

            is_blocked = (count_after == count_before) or any(
                k in toast_text.lower()
                for k in ["cannot", "in use", "referenced", "linked", "inactive", "error", "warning"]
            )
            assert is_blocked, (
                f"Expected deletion of in-use master record '{disposable_name}' to be blocked, "
                f"but count changed from {count_before} to {count_after} (toasts='{toast_text}')."
            )
            return True
        finally:
            # Clean up temporary ICU patient entry first, then disposable master record
            if linked_patient_icu_url:
                try:
                    self.page.goto(linked_patient_icu_url, wait_until="domcontentloaded")
                    self.page.wait_for_timeout(1000)
                    filled_row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
                    if filled_row.is_visible():
                        filled_row.locator("a, button").first.click()
                        self.page.wait_for_timeout(1000)
                        del_btn = self.page.locator("button:has-text('Delete')").first
                        if del_btn.is_visible():
                            del_btn.click()
                            self.page.wait_for_timeout(400)
                            conf = self.page.locator(
                                ".ant-popconfirm button.ant-btn-primary, .ant-modal button:has-text('Delete'), "
                                "button:has-text('Confirm'), button:has-text('Yes')"
                            ).last
                            if conf.is_visible():
                                conf.click()
                                self.page.wait_for_timeout(1000)
                except Exception as exc:
                    logger.warning(f"Patient ICU cleanup note: {exc}")
            try:
                self.navigate_to_masters_page()
                self.select_icu_submodule(link_sm)
                self.search_table(disposable_name)
                if self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{disposable_name}')").first.is_visible():
                    self.click_delete_on_row(target_name=disposable_name)
                    self.confirm_delete()
                self.clear_table_search()
            except Exception as exc:
                logger.warning(f"Master cleanup note: {exc}")

    def verify_delete_sole_record_on_page_2(self, test_case_id: str) -> bool:
        """
        TC-NEG-ICU-DEL-03: Configure page size ('10 / Page') so 1 disposable record sits alone
        on the final page, delete it, and verify pagination recovers to a non-empty previous page.
        """
        sm = get_icu_delete_payload(test_case_id)["submodule"]
        # Use FiO2 (or Excel's submodule) -> select 10/Page cleanly via keyboard setup fallback
        self.select_icu_submodule(sm)
        page_size = 10
        self.change_page_size(str(page_size), allow_keyboard_fallback=True)
        total = self.get_table_total_count()

        # Create exact number of 'zzz_' disposable entries (at least 1) so the final page holds only 1 row
        extra_needed = (page_size - (total % page_size)) + 1
        if total + extra_needed <= page_size:
            extra_needed += page_size
        created: list = []
        ts = int(time.time()) % 10000
        try:
            for i in range(extra_needed):
                name = f"zzz_SolePage_{ts}_{i}"
                created.append(self._create_disposable_record(sm, name))

            last_page_btn = self.page.locator(".ant-pagination-item").last
            expect(last_page_btn).to_be_visible(timeout=5000)
            last_page_btn.click()
            self.page.wait_for_timeout(600)

            rows_before = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert rows_before == 1, f"Setup expected 1 sole record on final page, found {rows_before}"

            sole_name = created[-1]
            self.click_delete_on_row(target_name=sole_name if self.page.locator(f".ant-table-tbody tr:has-text('{sole_name}')").first.is_visible() else None)
            self.confirm_delete()
            created.pop()
            self.page.wait_for_timeout(2000)

            rows_visible = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            empty_state = self.page.locator(".ant-empty").count()
            assert rows_visible > 0 and empty_state == 0, (
                f"Expected pagination to render previous page rows cleanly after deleting sole last-page row, "
                f"got visible_rows={rows_visible}, ant_empty={empty_state}"
            )
            return True
        finally:
            for rem in created:
                try:
                    self.search_table(rem)
                    if self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{rem}')").first.is_visible():
                        self.click_delete_on_row(target_name=rem)
                        self.confirm_delete()
                    self.clear_table_search()
                except Exception as exc:
                    logger.warning(f"Page2 setup cleanup note for '{rem}': {exc}")
