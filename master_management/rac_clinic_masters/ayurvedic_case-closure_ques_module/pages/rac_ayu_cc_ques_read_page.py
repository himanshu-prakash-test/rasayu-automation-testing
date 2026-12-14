"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires READ Page Object Model.
Implements 9 READ cases (TC-AYU-READ-POS-01..02, TC-AYU-READ-NEG-01,
TC-CC-READ-POS-01..02, TC-CC-READ-NEG-01, TC-QUES-READ-POS-01..02, TC-QUES-READ-NEG-01).
"""
import time
from playwright.sync_api import Page, expect

from .rac_ayu_cc_ques_base_page import RacAyuCcQuesBasePage
from ..rac_ayu_cc_ques_data import (
    AYURVEDIC_1_SUBMODULES,
    CASE_CLOSURE_6_SUBMODULES,
    QUESTIONNAIRES_3_SUBMODULES,
    get_acq_search_queries,
)


class RacAyuCcQuesReadPage(RacAyuCcQuesBasePage):
    """Coordinates all READ workflows under AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _verify_grid_controls_on_submodule(
        self,
        submodule: str,
        domain: str,
        check_sort: bool = True,
        check_history: bool = True,
        check_pagination: bool = False,
    ) -> None:
        """Reusable grid verifier: headers, Status badge (where present), sort, History, pagination."""
        self.select_submodule(submodule, domain=domain)
        headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
        assert len(headers) >= 4, f"[{submodule}] Expected >=4 columns, got {headers}"

        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
        if rows and submodule != "Configuration Templates":
            txt = "\n".join(r.inner_text() for r in rows)
            assert "Active" in txt or "Inactive" in txt, f"[{submodule}] Expected Status badge"

        if check_sort:
            status_hdr = self.page.locator("th:has-text('Status') .ant-table-column-sorters, th:has-text('Status')").first
            if status_hdr.count() > 0 and status_hdr.is_visible():
                status_hdr.click()
                self.wait_for_table_ready()
                status_hdr.click()
                self.wait_for_table_ready()

        if check_history:
            hist_btn = self.page.locator("main button:has-text('History')").first
            if hist_btn.count() > 0 and hist_btn.is_visible():
                hist_btn.click()
                self.page.wait_for_timeout(500)
                back_btn = self.page.locator("button:has-text('Back')").first
                overlay = self.page.locator(".ant-modal, .ant-drawer").last
                if overlay.count() > 0 and overlay.is_visible():
                    self.page.keyboard.press("Escape")
                    self.page.wait_for_timeout(200)
                elif back_btn.count() > 0 and back_btn.is_visible():
                    back_btn.click()
                    self.wait_for_table_ready()

        if check_pagination and self.get_table_total_count() > 10:
            size_sel = self.page.locator(".ant-pagination .ant-select, .ant-select:has-text('/ Page')").first
            if size_sel.count() > 0 and size_sel.is_visible():
                size_sel.click()
                self.page.wait_for_timeout(300)
                opts = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option").all()
                target_opt = next(
                    (o for o in opts if (o.get_attribute("title") or o.inner_text()).startswith("100 /")),
                    opts[-1] if opts else None,
                )
                if target_opt:
                    target_opt.scroll_into_view_if_needed()
                    target_opt.click()
                    self.wait_for_table_ready()

    def _verify_exact_partial_mixed_search(self, submodule: str, domain: str, target_hint: str, initial_terms: list) -> None:
        """Reusable exact/partial/mixed-case table search assertion scoped cleanly per sub-master."""
        self.select_submodule(submodule, domain=domain)
        initial_total = self.get_table_total_count()
        if initial_total == 0:
            return

        matched_term = ""
        for cand in [t for t in ([target_hint] + list(initial_terms or [])) if t]:
            self.search_table(cand)
            if self.page.locator(".ant-table-tbody tr.ant-table-row").count() > 0:
                matched_term = cand
                break
        if not matched_term:
            self.clear_table_search()

        cols = self.page.locator(".ant-table-tbody tr.ant-table-row").first.locator("td").all()
        start_idx = 0 if submodule == "Configuration Templates" else 1
        end_idx = 2 if submodule == "Configuration Templates" else 3
        seed_txt = next(
            (c.inner_text().strip() for c in cols[start_idx:end_idx] if c.inner_text().strip() and c.inner_text().strip() != "—"),
            "",
        )
        base = seed_txt or matched_term
        word = next((w for w in base.split() if len(w) >= 2), base)
        partial = word[: max(2, min(len(word), 6))]
        terms = [
            base,
            partial.lower(),
            "".join(ch.upper() if i % 2 else ch.lower() for i, ch in enumerate(partial)),
        ]
        if matched_term and matched_term not in terms and matched_term.lower() in base.lower():
            terms.append(matched_term)

        for q in terms:
            self.search_table(q)
            cnt = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert 0 < cnt <= initial_total, f"[{submodule}] Search '{q}' returned {cnt} rows (total={initial_total})"

        self.clear_table_search()
        assert self.get_table_total_count() == initial_total

    def _verify_nonexistent_special_reset(self, submodule: str, domain: str, non_existent: str, special_chars: str) -> None:
        """Reusable negative search check (0 rows for nonsense/special chars, restores total)."""
        self.select_submodule(submodule, domain=domain)
        initial_total = self.get_table_total_count()
        for q in [non_existent or "zzzz_999", special_chars or "@#$%"]:
            self.search_table(q)
            cnt = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert cnt == 0, f"[{submodule}] Expected 0 rows for '{q}', found {cnt}"
        self.clear_table_search()
        assert self.get_table_total_count() == initial_total

    # ==================== AYURVEDIC READ ====================

    def verify_ayurvedic_controls_dash_and_isolation(self, test_case_id: str) -> bool:
        """TC-AYU-READ-POS-01: Verify Line of Treatment grid, '—' empty desc, History, sort & RAC<->DWC isolation."""
        sm = AYURVEDIC_1_SUBMODULES[0]
        self._verify_grid_controls_on_submodule(sm, domain="AYURVEDIC", check_sort=True, check_history=True)

        temp = f"QA_AyuIso_{int(time.time()) % 100000}"
        self.select_submodule(sm, clinic_name="RAC", domain="AYURVEDIC")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=temp, description="", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp, "—", "Active"], search_query=temp)

            self.select_submodule(sm, clinic_name="DWC", domain="AYURVEDIC")
            self.search_table(temp)
            assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp}')").count() == 0, (
                f"RAC-only Line of Treatment '{temp}' leaked into DWC!"
            )
            self.clear_table_search()
            return True
        finally:
            self.cleanup_record(sm, temp, domain="AYURVEDIC")

    def verify_ayurvedic_search_variants(self, test_case_id: str) -> bool:
        """TC-AYU-READ-POS-02: Exact, partial, and mixed-case search in Line of Treatment."""
        q = get_acq_search_queries(test_case_id)
        self._verify_exact_partial_mixed_search("Line of Treatment", "AYURVEDIC", q["target_record"], q["positive_terms"])
        return True

    def verify_ayurvedic_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-AYU-READ-NEG-01: Non-existent and special char search + reset in Line of Treatment."""
        q = get_acq_search_queries(test_case_id)
        self._verify_nonexistent_special_reset("Line of Treatment", "AYURVEDIC", q["non_existent"], q["special_chars"])
        return True

    # ==================== CASE CLOSURE READ ====================

    def verify_case_closure_controls_and_isolation(self, test_case_id: str) -> bool:
        """TC-CC-READ-POS-01: Inspect all 6 Case Closure masters (special ':'/'()' titles), sort, History, RAC<->DWC."""
        for idx, sm in enumerate(CASE_CLOSURE_6_SUBMODULES):
            self._verify_grid_controls_on_submodule(sm, domain="CASE CLOSURE", check_sort=(idx < 3), check_history=(idx == 0))

        temp_cc = f"QA_CCIso_{int(time.time()) % 100000}"
        self.select_submodule("Place of Death", clinic_name="RAC", domain="CASE CLOSURE")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=temp_cc, description="", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_cc, "—", "Active"], search_query=temp_cc)

            self.select_submodule("Place of Death", clinic_name="DWC", domain="CASE CLOSURE")
            self.search_table(temp_cc)
            assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp_cc}')").count() == 0, (
                f"RAC-only Case Closure '{temp_cc}' leaked into DWC!"
            )
            self.clear_table_search()
            return True
        finally:
            self.cleanup_record("Place of Death", temp_cc, domain="CASE CLOSURE")

    def verify_case_closure_search_variants(self, test_case_id: str) -> bool:
        """TC-CC-READ-POS-02: Exact, partial, and mixed-case search across Case Closure masters."""
        q = get_acq_search_queries(test_case_id)
        for sm in ["Place of Death", "Reason (Case Closed)", "Referral Subtype"]:
            self._verify_exact_partial_mixed_search(sm, "CASE CLOSURE", q["target_record"], q["positive_terms"])
        return True

    def verify_case_closure_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-CC-READ-NEG-01: Non-existent & special char search + reset across Case Closure masters."""
        q = get_acq_search_queries(test_case_id)
        for sm in ["Place of Death", "Reason (Case Closed)"]:
            self._verify_nonexistent_special_reset(sm, "CASE CLOSURE", q["non_existent"], q["special_chars"])
        return True

    # ==================== QUESTIONNAIRES READ ====================

    def verify_questionnaires_controls_and_isolation(self, test_case_id: str) -> bool:
        """TC-QUES-READ-POS-01: Inspect all 3 Questionnaire tables, History, pagination, RAC<->DWC isolation."""
        for idx, sm in enumerate(QUESTIONNAIRES_3_SUBMODULES):
            self._verify_grid_controls_on_submodule(
                sm, domain="QUESTIONNAIRES", check_sort=True, check_history=(idx == 0), check_pagination=(idx in (0, 2))
            )

        temp_q = f"QA_QISO_{int(time.time()) % 100000}"
        self.select_submodule("Questionnaire Codes", clinic_name="RAC", domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=temp_q, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.select_submodule("Questionnaire Codes", clinic_name="DWC", domain="QUESTIONNAIRES")
            self.search_table(temp_q)
            assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp_q}')").count() == 0, (
                f"RAC-only Questionnaire Code '{temp_q}' leaked into DWC!"
            )
            self.clear_table_search()
            return True
        finally:
            self.cleanup_record("Questionnaire Codes", temp_q, domain="QUESTIONNAIRES")

    def verify_questionnaires_search_variants(self, test_case_id: str) -> bool:
        """TC-QUES-READ-POS-02: Exact, partial, and mixed-case search across all 3 Questionnaire sub-masters."""
        q = get_acq_search_queries(test_case_id)
        for sm in QUESTIONNAIRES_3_SUBMODULES:
            self._verify_exact_partial_mixed_search(sm, "QUESTIONNAIRES", q["target_record"], q["positive_terms"])
        return True

    def verify_questionnaires_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-QUES-READ-NEG-01: Non-existent & special char search + clear across Questionnaire sub-masters."""
        q = get_acq_search_queries(test_case_id)
        for sm in ["Questionnaire Codes", "Configuration Templates"]:
            self._verify_nonexistent_special_reset(sm, "QUESTIONNAIRES", q["non_existent"], q["special_chars"])
        return True
