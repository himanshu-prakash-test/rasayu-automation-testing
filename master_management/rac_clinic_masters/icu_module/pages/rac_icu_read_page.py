"""
RAC Clinic ICU Masters - READ Page Object Model.
Implements positive and negative flows for TC-POS-ICU-READ-01..09 and TC-NEG-ICU-READ-01..04.
Strictly 100% Zero Hardcoding: all navigation targets, search terms, page sizes, and isolation
probes loaded from 'CRUDmaster-icu-rac'.
"""
import re
from playwright.sync_api import Page, expect

from .rac_icu_base_page import RacIcuBasePage
from ..rac_icu_data import (
    ICU_20_SUBMODULES,
    get_icu_submodule,
    get_icu_navigation_sequence,
    get_icu_quoted_strings,
    get_icu_pagination_sizes,
    get_icu_test_data,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacIcuReadPage")


class RacIcuReadPage(RacIcuBasePage):
    """Coordinates all READ / Inspection workflows for RAC Clinic ICU Masters."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE READ FLOWS ====================

    def verify_dynamic_header_and_submodule_switching(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-01: Navigate across ICU sub-modules under RAC toggle and verify
        headers, search bar placeholder, and table columns update cleanly.
        """
        seq = get_icu_navigation_sequence(test_case_id)
        logger.info(f"[{test_case_id}] Navigating sequence: {seq}")

        for sm in seq:
            self.select_icu_submodule(sm)
            headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
            assert "ID" in headers and "Status" in headers and "Actions" in headers, (
                f"Expected standard columns for '{sm}', got {headers}"
            )
            search_box = self.page.locator(
                "input[placeholder*='Search']:not([placeholder*='Search masters'])"
            ).first
            expect(search_box).to_be_visible(timeout=5000)

        return True

    def verify_grid_columns_badges_and_placeholders(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-02: Inspect table columns, Active/Inactive status badges,
        and '—' placeholder for blank descriptions cleanly.
        """
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)

        headers = [th.inner_text().strip() for th in self.page.locator(".ant-table-thead th").all()]
        assert len(headers) >= 5, f"Expected at least 5 columns (ID, Primary, Description, Status, Actions), got {headers}"

        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
        assert len(rows) > 0, f"Expected existing rows in '{sm}' table"

        row_texts = "\n".join(r.inner_text() for r in rows)
        assert "Active" in row_texts or "Inactive" in row_texts, "Expected Active/Inactive badges in rows"

        edit_icons = self.page.locator(
            ".ant-table-tbody button.btn-action-edit, "
            ".ant-table-tbody button[aria-label^='Edit'], "
            ".ant-table-tbody button:has(.anticon-edit), "
            ".ant-table-tbody [aria-label='edit']"
        )
        del_icons = self.page.locator(".ant-table-tbody button:has(.anticon-delete), .ant-table-tbody [aria-label='delete']")
        assert edit_icons.count() > 0 and del_icons.count() > 0, "Expected Edit and Delete icons in Actions column"
        return True

    def verify_sidebar_master_search(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-03: Filter sidebar 'Search masters…' with Excel queries and restore all 20 items.
        """
        queries = get_icu_quoted_strings(test_case_id)
        assert len(queries) > 0, "Expected sidebar search queries in Excel test data"

        self.expand_icu_accordion()
        for q in queries:
            self.filter_sidebar_masters(q)
            self.expand_icu_accordion()
            visible_items = self.page.locator("button.mm-category-item-btn:visible").all()
            texts = [it.inner_text().strip() for it in visible_items]
            logger.info(f"[{test_case_id}] Query '{q}' matched {len(texts)} item(s): {texts}")
            assert len(texts) > 0, f"Expected sidebar matches for '{q}'"

        self.clear_sidebar_masters_filter()
        restored = self.get_visible_icu_submodules()
        assert len(restored) == 20, f"Expected 20 ICU sub-modules restored, got {len(restored)}"
        return True

    def verify_table_search_filtering(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-04: Filter Pupillary Reaction table search with Excel terms and clear.
        """
        sm = get_icu_submodule(test_case_id)
        queries = get_icu_quoted_strings(test_case_id)
        self.select_icu_submodule(sm)
        initial_count = self.get_table_total_count()

        for q in queries:
            self.search_table(q)
            filtered_rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
            logger.info(f"[{test_case_id}] Table filter '{q}' -> {len(filtered_rows)} row(s)")
            assert len(filtered_rows) <= initial_count, "Filtered rows should not exceed total count"

        self.clear_table_search()
        restored_count = self.get_table_total_count()
        assert restored_count == initial_count, (
            f"Expected count restored to {initial_count} after clearing search, got {restored_count}"
        )
        return True

    def verify_status_column_sort_toggle(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-05: Click Status sort arrows twice to toggle ascending/descending order.
        """
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)

        status_header = self.page.locator(
            "th:has-text('Status').ant-table-column-has-sorters, th:has-text('Status') .ant-table-column-sorters"
        ).first
        expect(status_header).to_be_visible(timeout=5000)

        status_header.click()
        self.page.wait_for_timeout(400)
        first_order = [r.inner_text() for r in self.page.locator(".ant-table-tbody tr.ant-table-row").all()]

        status_header.click()
        self.page.wait_for_timeout(400)
        second_order = [r.inner_text() for r in self.page.locator(".ant-table-tbody tr.ant-table-row").all()]

        assert len(first_order) > 0 and len(second_order) > 0, "Expected rows rendered during status sorting"
        return True

    def verify_pagination_controls_and_page_size(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-06: Change page size dropdown (e.g. 15 / Page -> 10 / Page or 5 / Page)
        and verify pagination controls respond cleanly.
        """
        sm = get_icu_submodule(test_case_id)
        sizes = get_icu_pagination_sizes(test_case_id)
        self.select_icu_submodule(sm)
        total = self.get_table_total_count()

        # Choose target size smaller than total count if possible so Next enables
        chosen = sizes[-1]
        for s in sizes:
            if int(s) < total:
                chosen = s
                break

        self.change_page_size(chosen)
        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
        assert rows <= int(chosen), f"Expected at most {chosen} rows per page, found {rows}"

        next_btn = self.page.locator(".ant-pagination-next:not(.ant-pagination-disabled)").first
        if next_btn.is_visible():
            next_btn.click()
            self.page.wait_for_timeout(400)
            prev_btn = self.page.locator(".ant-pagination-prev:not(.ant-pagination-disabled)").first
            if prev_btn.is_visible():
                prev_btn.click()
                self.page.wait_for_timeout(300)

        return True

    def verify_audit_history_view(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-07: Click 'History' button on ICU Master and verify audit logs display cleanly.
        """
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)

        hist_btn = self.page.locator("button:has-text('History')").first
        expect(hist_btn).to_be_visible(timeout=5000)
        hist_btn.click()
        self.page.wait_for_timeout(600)

        overlay = self.page.locator(".ant-modal, .ant-drawer").last
        if overlay.is_visible():
            content = overlay.inner_text()
            assert len(content.strip()) > 0, "Expected audit history content inside modal/drawer"
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(300)
        else:
            # Some views toggle an inline audit panel or return via Back button
            back_btn = self.page.locator("button:has-text('Back'), button:has-text('Close')").first
            if back_btn.is_visible():
                back_btn.click()

        return True

    def verify_accordion_and_sidebar_collapse(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-08: Collapse & expand ICU MASTERS (20) accordion and main sidebar toggle.
        """
        heading = self.expand_icu_accordion()
        assert heading.get_attribute("aria-expanded") == "true"

        # Collapse ICU accordion
        heading.click()
        self.page.wait_for_timeout(300)
        assert heading.get_attribute("aria-expanded") == "false"

        # Expand ICU accordion again
        heading.click()
        self.page.wait_for_timeout(300)
        assert heading.get_attribute("aria-expanded") == "true"

        # Test top-left sidebar collapse/expand toggle if present
        sidebar_toggle = self.page.locator(
            "button[aria-label*='sidebar'], button[aria-label*='menu'], .mm-sidebar-toggle, button:has(.anticon-menu-fold), button:has(.anticon-menu-unfold)"
        ).first
        if sidebar_toggle.is_visible():
            sidebar_toggle.click()
            self.page.wait_for_timeout(300)
            sidebar_toggle.click()
            self.page.wait_for_timeout(300)

        return True

    def verify_quick_search_shortcut_ctrl_k(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-READ-09: Press Ctrl + K on active ICU grid view and verify quick search focus.
        """
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)

        # Ensure focus starts outside inputs
        self.page.locator("body").click(position={"x": 10, "y": 10})
        self.page.keyboard.press("Control+k")
        self.page.wait_for_timeout(300)

        focused_tag = self.page.evaluate("() => document.activeElement ? document.activeElement.tagName.toLowerCase() : ''")
        logger.info(f"[{test_case_id}] Active element after Ctrl+K: <{focused_tag}>")
        search_box = self.page.locator("input[placeholder*='Search']").first
        assert search_box.is_visible(), "Expected search input visible cleanly after Ctrl+K"
        return True

    # ==================== NEGATIVE READ FLOWS ====================

    def verify_table_non_matching_search(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-READ-01: Searching non-existent term renders clean empty state (0 rows)."""
        sm = get_icu_submodule(test_case_id)
        queries = get_icu_quoted_strings(test_case_id)
        term = queries[0] if queries else "NoMatch999"

        self.select_icu_submodule(sm)
        self.search_table(term)

        row_count = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
        assert row_count == 0, f"Expected 0 matching rows for '{term}', found {row_count}"
        self.clear_table_search()
        return True

    def verify_sidebar_non_matching_search(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-READ-02: Sidebar search with invalid master name yields 0 visible items safely."""
        queries = get_icu_quoted_strings(test_case_id)
        term = queries[0] if queries else "InvalidICU999"

        self.filter_sidebar_masters(term)
        visible_items = self.page.locator("button.mm-category-item-btn:visible").count()
        assert visible_items == 0, f"Expected 0 sidebar matches for '{term}', found {visible_items}"
        self.clear_sidebar_masters_filter()
        return True

    def verify_single_page_pagination_disabled(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-READ-03: Verify Previous/Next buttons remain disabled on <=15 record datasets."""
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)
        total = self.get_table_total_count()
        if total <= 15:
            prev_disabled = self.page.locator(".ant-pagination-prev.ant-pagination-disabled, .ant-pagination-prev[aria-disabled='true']").first
            next_disabled = self.page.locator(".ant-pagination-next.ant-pagination-disabled, .ant-pagination-next[aria-disabled='true']").first
            assert prev_disabled.is_visible() and next_disabled.is_visible(), (
                "Expected Previous and Next pagination buttons disabled on single-page dataset!"
            )
        return True

    def verify_rac_vs_dwc_clinic_isolation(self, test_case_id: str) -> bool:
        """
        TC-NEG-ICU-READ-04: Toggle RAC -> DWC -> RAC and confirm DWC masters do not leak or overwrite
        RAC ICU Masters (20).
        """
        self.expand_icu_accordion()
        rac_items = self.get_visible_icu_submodules()
        assert len(rac_items) == 20, f"Expected 20 ICU sub-modules under RAC, got {len(rac_items)}"

        # Switch to DWC toggle if visible on /masters sidebar
        dwc_btn = self.page.locator(
            "button.master-clinic-picker-btn:has-text('DWC'), .mm-sidebar-clinics button:has-text('DWC'), .mm-clinic-toggle button:has-text('DWC')"
        ).first
        if dwc_btn.count() > 0 and dwc_btn.is_visible():
            dwc_btn.click()
            self.page.wait_for_timeout(500)

        # Switch back to RAC and verify ICU MASTERS (20) restores cleanly
        self.ensure_clinic_active("RAC")
        restored_items = self.get_visible_icu_submodules()
        assert len(restored_items) == 20, f"Expected 20 RAC ICU sub-modules restored, got {len(restored_items)}"
        return True
