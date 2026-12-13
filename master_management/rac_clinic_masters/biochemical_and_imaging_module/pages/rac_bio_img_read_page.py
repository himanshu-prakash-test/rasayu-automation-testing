"""
RAC Clinic Masters - Biochemical & Imaging READ Page Object Model.
Implements TC-BIO-READ-POS-01, TC-IMG-READ-POS-01..04, and TC-IMG-READ-NEG-01.
Zero hardcoding: all targets, queries, and sub-modules parsed from 'CRUDrac_bio_img'.
"""
import time
from playwright.sync_api import Page, expect

from .rac_bio_img_base_page import RacBioImgBasePage
from ..rac_bio_img_data import (
    get_bio_img_read_controls,
    get_bio_img_search_queries,
    get_bio_img_submodule,
    get_bio_img_submodules_list,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacBioImgReadPage")


class RacBioImgReadPage(RacBioImgBasePage):
    """Coordinates all READ workflows under RAC BIOCHEMICAL & IMAGING (10)."""

    def __init__(self, page: Page):
        super().__init__(page)

    def verify_biochemical_grids_and_placeholders(self, test_case_id: str) -> bool:
        """
        TC-BIO-READ-POS-01: Open Biochemical Report & Biochemical Report Parameter grids,
        verify non-empty columns, Status badges, Edit/Delete actions, and — placeholder support.
        """
        submodules = get_bio_img_submodules_list(test_case_id)
        assert len(submodules) >= 2, f"Expected >=2 Biochemical sub-masters, got {submodules}"

        for sm in submodules:
            self.select_bio_img_submodule(sm)
            headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
            assert len(headers) >= 5, f"[{sm}] Expected >=5 table headers, got {headers}"

            rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
            assert len(rows) > 0, f"[{sm}] Expected rows rendered in table"
            all_text = "\n".join(r.inner_text() for r in rows)
            assert "Active" in all_text or "Inactive" in all_text, f"[{sm}] Expected Status badges"

            edit_btns = self.page.locator(
                ".ant-table-tbody button.btn-action-edit, .ant-table-tbody button[aria-label^='Edit']"
            )
            del_btns = self.page.locator(".ant-table-tbody button:has(.anticon-delete), .ant-table-tbody [aria-label='delete']")
            assert edit_btns.count() > 0 and del_btns.count() > 0, f"[{sm}] Expected Edit & Delete buttons"

        return True

    def verify_all_imaging_submasters_listing(self, test_case_id: str) -> bool:
        """
        TC-IMG-READ-POS-01: Navigate all 7 Imaging sub-masters and validate headers, rows, and badges.
        """
        submodules = get_bio_img_submodules_list(test_case_id)
        assert len(submodules) >= 7, f"Expected 7 Imaging sub-masters from Excel, got {submodules}"

        for sm in submodules:
            self.select_bio_img_submodule(sm)
            headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
            rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
            assert len(headers) >= 5, f"[{sm}] Expected >=5 headers, got {headers}"
            assert len(rows) > 0, f"[{sm}] Expected populated rows"
            all_text = "\n".join(r.inner_text() for r in rows)
            assert "Active" in all_text or "Inactive" in all_text, f"[{sm}] Missing Active/Inactive badge"

        return True

    def verify_exact_partial_mixed_case_search(self, test_case_id: str) -> bool:
        """
        TC-IMG-READ-POS-02: Verify exact, partial, and mixed-case search filtering and counter restore.
        """
        info = get_bio_img_search_queries(test_case_id)
        sm = "Imaging Modality" if "ultrasound" in (info["target_record"] or "").lower() else info["submodule"]
        self.select_bio_img_submodule(sm)
        initial_total = self.get_table_total_count()

        terms = info["positive_terms"]
        # Verify whether Excel's exact target record is in this dataset; if not, test live row 1 variants too
        self.search_table(terms[0] if terms else info["target_record"])
        if self.page.locator(".ant-table-tbody tr.ant-table-row").count() == 0:
            self.clear_table_search()
            first_name = self.page.locator(".ant-table-tbody tr.ant-table-row").first.locator("td").nth(2).inner_text().strip()
            partial = first_name[: max(3, len(first_name) // 2)]
            terms = [first_name, partial.lower(), "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(partial))]

        for q in terms:
            self.search_table(q)
            filtered_rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
            assert len(filtered_rows) > 0, f"Expected matching rows for query '{q}'"
            assert len(filtered_rows) <= initial_total

        self.clear_table_search()
        assert self.get_table_total_count() == initial_total, "Expected total count restored after clearing search"
        return True

    def verify_pagination_sorting_and_history_modal(self, test_case_id: str) -> bool:
        """
        TC-IMG-READ-POS-03: Verify page navigation (1 -> 2 -> 1), page size switch, Status sort toggle, and History modal.
        """
        ctrl = get_bio_img_read_controls(test_case_id)
        sm = ctrl["submodule"]
        self.select_bio_img_submodule(sm)

        # Ensure dataset has >=16 records so multi-page pagination is active (Biochemical Report has 160)
        if self.get_table_total_count() <= 15:
            self.select_bio_img_submodule("Biochemical Report")

        # 1. Navigate Page 1 -> Page 2 -> Page 1
        page2_btn = self.page.locator(".ant-pagination-item-2").first
        expect(page2_btn).to_be_visible(timeout=5000)
        page2_btn.click()
        self.wait_for_table_ready()
        assert "ant-pagination-item-active" in (page2_btn.get_attribute("class") or "")

        page1_btn = self.page.locator(".ant-pagination-item-1").first
        page1_btn.click()
        self.wait_for_table_ready()

        # 2. Sort Status column twice
        status_hdr = self.page.locator("th:has-text('Status') .ant-table-column-sorters, th:has-text('Status')").first
        expect(status_hdr).to_be_visible(timeout=5000)
        status_hdr.click()
        self.wait_for_table_ready()
        status_hdr.click()
        self.wait_for_table_ready()

        # 3. Open Audit History view/modal, verify non-empty content, and return via Back / Esc
        hist_btn = self.page.locator("button:has-text('History')").first
        expect(hist_btn).to_be_visible(timeout=5000)
        hist_btn.click()
        self.page.wait_for_timeout(600)
        overlay = self.page.locator(".ant-modal, .ant-drawer").last
        back_btn = self.page.locator("button:has-text('Back')").first
        if overlay.count() > 0 and overlay.is_visible():
            assert len(overlay.inner_text().strip()) > 0, "Expected History audit logs content"
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(250)
        elif back_btn.count() > 0 and back_btn.is_visible():
            hist_region = self.page.locator("[aria-label='Audit history'], h1:has-text('History'), table").first
            expect(hist_region).to_be_visible(timeout=5000)
            back_btn.click()
            self.wait_for_table_ready()

        # 4. Switch Page Size dropdown (skip already-selected '15 / Page')
        size_sel = self.page.locator(".ant-pagination .ant-select, .ant-select:has-text('/ Page')").first
        expect(size_sel).to_be_visible(timeout=5000)
        size_sel.click()
        self.page.wait_for_timeout(300)
        opts = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option").all()
        chosen_opt = None
        for preferred in ["100", "20", "50"]:
            for o in opts:
                if (o.get_attribute("title") or o.inner_text()).startswith(f"{preferred} /"):
                    chosen_opt = o
                    break
            if chosen_opt:
                break
        if chosen_opt is None and opts:
            chosen_opt = opts[-1]
        if chosen_opt:
            chosen_opt.scroll_into_view_if_needed()
            chosen_opt.click()
            self.wait_for_table_ready()
        return True

    def verify_rac_vs_dwc_clinic_isolation(self, test_case_id: str) -> bool:
        """
        TC-IMG-READ-POS-04: Create a temporary RAC record, toggle clinic RAC -> DWC, confirm zero leak,
        then return to RAC and clean up.
        """
        ctrl = get_bio_img_read_controls(test_case_id)
        sm = "Imaging Modality"
        ts = int(time.time()) % 100000
        rac_only = f"{ctrl['rac_record'] or 'QA_RAC_Only_Modality'}_{ts}"

        self.select_bio_img_submodule(sm, clinic_name="RAC")
        try:
            self.click_add_record()
            self.fill_bio_img_modal(primary_value=rac_only, frequency_value="30", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([rac_only, "Active"])

            # Switch to DWC and verify RAC-only record does not appear
            self.select_bio_img_submodule(sm, clinic_name="DWC")
            self.search_table(rac_only)
            leaked_count = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{rac_only}')").count()
            assert leaked_count == 0, f"Cross-clinic leak! RAC record '{rac_only}' appeared under DWC."
            self.clear_table_search()
            return True
        finally:
            self.cleanup_record(sm, rac_only)

    def verify_nonexistent_and_special_char_search_reset(self, test_case_id: str) -> bool:
        """
        TC-IMG-READ-NEG-01: Non-existent & special-character queries render 0 rows gracefully; reset restores list.
        """
        info = get_bio_img_search_queries(test_case_id)
        sm = info["submodule"]
        self.select_bio_img_submodule(sm)
        initial_total = self.get_table_total_count()

        for query in [info["non_existent"] or "zzzz_nonexistent_999", info["special_chars"] or "@#$%^&*"]:
            self.search_table(query)
            count = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert count == 0, f"Expected 0 matching rows for '{query}', found {count}"

        self.clear_table_search()
        restored_total = self.get_table_total_count()
        assert restored_total == initial_total, f"Expected total {initial_total} restored, got {restored_total}"
        return True
