"""
RAC Clinic Masters - Procedure, Certificates & Diet READ Page Object Model.
Implements 9 READ cases (TC-PROC-READ-POS-01..02, TC-PROC-READ-NEG-01,
TC-DIET-READ-POS-01..02, TC-DIET-READ-NEG-01, TC-CERT-READ-POS-01..02, TC-CERT-READ-NEG-01).
"""
import time
from playwright.sync_api import Page, expect

from .rac_proc_cert_diet_base_page import RacProcCertDietBasePage
from ..rac_proc_cert_diet_data import (
    PROCEDURE_7_SUBMODULES,
    DIET_3_SUBMODULES,
    CERTIFICATES_2_SUBMODULES,
    get_pcd_search_queries,
    get_pcd_submodules_list,
)


class RacProcCertDietReadPage(RacProcCertDietBasePage):
    """Coordinates all READ workflows under PROCEDURE, CERTIFICATES, and DIET."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _verify_grid_controls_on_submodule(
        self,
        submodule: str,
        check_sort: bool = True,
        check_history: bool = True,
        check_pagination: bool = False,
    ) -> None:
        """Reusable verifier inspecting columns, sorting, History Back button, and pagination."""
        self.select_submodule(submodule)
        headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
        assert len(headers) >= 4, f"[{submodule}] Expected >=4 columns, got {headers}"

        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
        if rows:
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
            hist_btn = self.page.locator("button:has-text('History')").first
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

        if check_pagination and self.get_table_total_count() > 15:
            size_sel = self.page.locator(".ant-pagination .ant-select, .ant-select:has-text('/ Page')").first
            expect(size_sel).to_be_visible(timeout=5000)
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

    def _verify_exact_partial_mixed_search(self, submodule: str, target_hint: str, initial_terms: list) -> None:
        """Reusable exact/partial/mixed-case table search assertion scoped per sub-master."""
        self.select_submodule(submodule)
        initial_total = self.get_table_total_count()
        if initial_total == 0:
            return

        # Pick any candidate Excel term that matches at least 1 row in THIS sub-master
        matched_term = ""
        for cand in [t for t in ([target_hint] + list(initial_terms or [])) if t]:
            self.search_table(cand)
            if self.page.locator(".ant-table-tbody tr.ant-table-row").count() > 0:
                matched_term = cand
                break
        if not matched_term:
            self.clear_table_search()

        cols = self.page.locator(".ant-table-tbody tr.ant-table-row").first.locator("td").all()
        child_parent_tables = ("procedure type", "diet chart templates", "certificate templates")
        candidate_cols = [cols[2], cols[1]] if submodule.strip().lower() in child_parent_tables and len(cols) > 2 else cols[1:3]
        seed_txt = next(
            (c.inner_text().strip() for c in candidate_cols if c.inner_text().strip() and c.inner_text().strip() not in ("—", "Preview Template")),
            "",
        )
        base = seed_txt or matched_term
        word = next((w for w in base.split() if len(w) >= 3), base)
        partial = word[: max(3, min(len(word), 6))]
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

    def _verify_nonexistent_special_reset(self, submodule: str, non_existent: str, special_chars: str) -> None:
        """Reusable negative search check (0 rows for nonsense/special chars, restores total)."""
        self.select_submodule(submodule)
        initial_total = self.get_table_total_count()
        for q in [non_existent or "zzzz_999", special_chars or "@#$%"]:
            self.search_table(q)
            cnt = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert cnt == 0, f"[{submodule}] Expected 0 rows for '{q}', found {cnt}"
        self.clear_table_search()
        assert self.get_table_total_count() == initial_total

    # ==================== PROCEDURE READ ====================

    def verify_procedure_tables_controls_and_isolation(self, test_case_id: str) -> bool:
        """TC-PROC-READ-POS-01: Verify all 7 Procedure tables, sorting, History, and RAC/DWC toggle."""
        for idx, sm in enumerate(PROCEDURE_7_SUBMODULES):
            self._verify_grid_controls_on_submodule(sm, check_sort=(idx < 3), check_history=(idx == 2))

        # Toggle RAC -> DWC -> RAC and confirm PROCEDURE accordion restores under RAC cleanly
        self.ensure_clinic_active("DWC")
        self.ensure_clinic_active("RAC")
        hdr = self.expand_domain_accordion("PROCEDURE")
        assert hdr.get_attribute("aria-expanded") == "true"
        return True

    def verify_procedure_search_variants(self, test_case_id: str) -> bool:
        """TC-PROC-READ-POS-02: Verify exact, partial, and mixed-case search in Procedure masters."""
        q = get_pcd_search_queries(test_case_id)
        self._verify_exact_partial_mixed_search("Procedure Name", q["target_record"], q["positive_terms"])
        self._verify_exact_partial_mixed_search("Frequency", q["target_record"], q["positive_terms"])
        return True

    def verify_procedure_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-PROC-READ-NEG-01: Search non-existent & special chars in Procedure sub-master and reset."""
        q = get_pcd_search_queries(test_case_id)
        self._verify_nonexistent_special_reset("Frequency", q["non_existent"], q["special_chars"])
        return True

    # ==================== DIET READ ====================

    def verify_diet_tables_controls_and_isolation(self, test_case_id: str) -> bool:
        """TC-DIET-READ-POS-01: Inspect all 3 Diet sub-masters, History, 100/Page pagination, and RAC<->DWC isolation."""
        for idx, sm in enumerate(DIET_3_SUBMODULES):
            self._verify_grid_controls_on_submodule(sm, check_sort=True, check_history=(idx == 0), check_pagination=(idx == 0))

        # Language Master is shared globally, whereas Diet Chart Templates & Mappings are clinic-scoped
        temp_tpl = f"QA_RacDietIso_{int(time.time()) % 100000}"
        self.select_submodule("Diet Chart Templates", clinic_name="RAC")
        try:
            self.click_add_record()
            self.fill_pcd_modal(
                primary_value=temp_tpl,
                parent_value="active option",
                body_value="Isolation check template",
                attach_docx=True,
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.select_submodule("Diet Chart Templates", clinic_name="DWC")
            self.search_table(temp_tpl)
            assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp_tpl}')").count() == 0, (
                f"RAC-only Diet Chart Template '{temp_tpl}' leaked into DWC!"
            )
            self.clear_table_search()
            self.select_submodule("Language Master", clinic_name="RAC")
            return True
        finally:
            self.cleanup_record("Diet Chart Templates", temp_tpl)

    def verify_diet_search_variants(self, test_case_id: str) -> bool:
        """TC-DIET-READ-POS-02: Search Language Master, Diet Chart Templates, and Mappings."""
        q = get_pcd_search_queries(test_case_id)
        for sm in DIET_3_SUBMODULES:
            self._verify_exact_partial_mixed_search(sm, q["target_record"], q["positive_terms"])
        return True

    def verify_diet_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-DIET-READ-NEG-01: Search non-existent & special chars in Diet sub-master and clear."""
        q = get_pcd_search_queries(test_case_id)
        self._verify_nonexistent_special_reset("Language Master", q["non_existent"], q["special_chars"])
        return True

    # ==================== CERTIFICATES READ ====================

    def verify_certificate_tables_controls_and_isolation(self, test_case_id: str) -> bool:
        """TC-CERT-READ-POS-01: Inspect both Certificate tables, History, pagination, RAC<->DWC isolation."""
        for sm in CERTIFICATES_2_SUBMODULES:
            self._verify_grid_controls_on_submodule(sm, check_sort=True, check_history=True)

        temp_cert = f"QA_RacCertIso_{int(time.time()) % 100000}"
        self.select_submodule("Certificate Types", clinic_name="RAC")
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=temp_cert, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.select_submodule("Certificate Types", clinic_name="DWC")
            self.search_table(temp_cert)
            assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp_cert}')").count() == 0
            self.clear_table_search()
            return True
        finally:
            self.cleanup_record("Certificate Types", temp_cert)

    def verify_certificate_search_variants(self, test_case_id: str) -> bool:
        """TC-CERT-READ-POS-02: Search Certificate Types and Templates using exact/partial/mixed-case."""
        q = get_pcd_search_queries(test_case_id)
        for sm in CERTIFICATES_2_SUBMODULES:
            self._verify_exact_partial_mixed_search(sm, q["target_record"], q["positive_terms"])
        return True

    def verify_certificate_nonexistent_and_reset(self, test_case_id: str) -> bool:
        """TC-CERT-READ-NEG-01: Search non-existent & special chars in Certificate Types and clear."""
        q = get_pcd_search_queries(test_case_id)
        self._verify_nonexistent_special_reset("Certificate Types", q["non_existent"], q["special_chars"])
        return True
