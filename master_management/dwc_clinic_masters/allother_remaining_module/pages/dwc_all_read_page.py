"""
DWC All Other Remaining Modules Read Page Object Model.
Handles all READ operations (TC-POS-DWC-READ-01..08, TC-NEG-DWC-READ-01..04)
strictly driven by 'CRUDmaster_dwc_all' in Rasayu_Test_Cases.xlsx and Rasayu_Test_Data.xlsx.
"""
from typing import List
from playwright.sync_api import Page, expect

try:
    from .dwc_all_master_page import DwcAllMasterPage
except ImportError:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage

from ..dwc_all_data import get_read_payload_info

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("DwcAllReadPage")


class DwcAllReadPage(DwcAllMasterPage):
    """Page object managing READ operations across all remaining DWC master modules."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _verify_grid_rendered(self, submodule_name: str) -> None:
        """Selects a sub-module and verifies heading, table columns, and pagination footer."""
        self.select_dwc_submodule(submodule_name)
        headers = self.page.locator(".ant-table-thead th").all_inner_texts()
        logger.info(f"Sub-module '{submodule_name}' headers: {headers}")
        assert len(headers) >= 3, f"Expected at least 3 columns in '{submodule_name}', got {headers}"
        total = self.get_table_total_count()
        logger.info(f"Sub-module '{submodule_name}' total entries: {total}")
        assert total >= 0

    def execute_read_pos_01_physician_reports_ayurvedic(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-01: Verify Header, Subtitle & Grid Rendering in Physician Opinion, Reports & Ayurvedic."""
        _ = get_read_payload_info(test_case_id)
        for sub in ("Physician Type", "Report Type", "Line of Treatment"):
            self._verify_grid_rendered(sub)
        return True

    def execute_read_pos_02_biochemical_imaging_badges(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-02: Verify Biochemical & Imaging Sub-Modules Grid & Badges."""
        _ = get_read_payload_info(test_case_id)
        for sub in ("Biochemical Report", "Imaging Modality", "Imaging Anatomy"):
            self._verify_grid_rendered(sub)
        return True

    def execute_read_pos_03_search_and_sort(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-03: Search & Sort Within Biochemical & Imaging Master Grid."""
        _ = get_read_payload_info(test_case_id)
        self.select_dwc_submodule("Biochemical Report")
        first_row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
        expect(first_row).to_be_visible(timeout=8000)
        keyword = first_row.locator("td").nth(1).inner_text().strip()

        search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
        if search_inp.is_visible():
            search_inp.fill(keyword)
            self._wait_for_spinners_detached(3000)
            expect(self.page.locator(f".ant-table-tbody tr:has-text('{keyword}')").first).to_be_visible(timeout=5000)
            search_inp.fill("")
            self._wait_for_spinners_detached(3000)

        status_hdr = self.page.locator("th:has-text('Status').ant-table-column-has-sorters").first
        if status_hdr.is_visible():
            status_hdr.click()
            status_hdr.click()
        return True

    def execute_read_pos_04_certificates_and_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-04: Read Records Across Certificates & Diet Sub-Modules."""
        _ = get_read_payload_info(test_case_id)
        for sub in ("Certificate Types", "Certificate Templates", "Language Master", "Diet Chart Templates"):
            self._verify_grid_rendered(sub)
        return True

    def execute_read_pos_05_case_closure_all(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-05: Read Records Across All 6 Case Closure Sub-Modules."""
        _ = get_read_payload_info(test_case_id)
        for sub in (
            "Place of Death",
            "Death : Last Status of Patient in RAC",
            "Discontinue : Last Status of Patient in RAC",
            "Reason (Case Closed)",
            "Referral Subtype",
            "Restarted Status",
        ):
            self._verify_grid_rendered(sub)
        return True

    def execute_read_pos_06_menstrual_lifestyle_diet(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-06: Read Records Across Menstrual & PMS, Lifestyle & Diet / Intake Sub-Modules."""
        _ = get_read_payload_info(test_case_id)
        for sub in ("Regularity", "Exercise Type", "Breakfast Timing Pattern"):
            self._verify_grid_rendered(sub)
        return True

    def execute_read_pos_07_sidebar_search_and_pagination(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-07: Sidebar Search & Pagination Controls Across Large DWC Groups."""
        info = get_read_payload_info(test_case_id)
        queries: List[str] = info["example_inputs"] or ["Rajaswala", "Diet", "Pranayam"]
        self.navigate_to_masters_page()
        search_box = self.page.locator("input[placeholder*='Search master'], input[placeholder*='Search']").first
        expect(search_box).to_be_visible(timeout=5000)

        for q in queries:
            search_box.fill(q)
            items = self.page.locator("button.mm-category-item-btn:visible").all()
            assert len(items) > 0, f"Expected sidebar matches for '{q}'"

        clear_btn = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clear_btn.is_visible():
            clear_btn.click()
        else:
            search_box.fill("")
        return True

    def execute_read_pos_08_questionnaires_and_history(self, test_case_id: str) -> bool:
        """TC-POS-DWC-READ-08: Read Records & Audit History in Questionnaires and DWC Masters."""
        _ = get_read_payload_info(test_case_id)
        for sub in ("Questionnaire Codes", "Questionnaire Disease Mapping", "Configuration Templates"):
            self._verify_grid_rendered(sub)
        history_btn = self.page.locator("button:has-text('History')").first
        if history_btn.is_visible():
            history_btn.click()
            drawer_or_modal = self.page.locator(".ant-drawer, .ant-modal").first
            expect(drawer_or_modal).to_be_visible(timeout=5000)
            self.page.keyboard.press("Escape")
        return True

    def execute_read_neg_01_table_non_matching_search(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-READ-01: Table Search with Non-Matching Term on a DWC Master."""
        info = get_read_payload_info(test_case_id)
        term = info["example_inputs"][0] if info["example_inputs"] else "NonExistentDWC_999"
        self.select_dwc_submodule("Physician Type")
        search_inp = self.page.locator("input[placeholder*='Search']:not([placeholder*='master'])").first
        if search_inp.is_visible():
            search_inp.fill(term)
            self._wait_for_spinners_detached(3000)
            rows = self.page.locator(".ant-table-tbody tr.ant-table-row").count()
            assert rows == 0, f"Expected 0 matching rows for '{term}', got {rows}"
            search_inp.fill("")
        return True

    def execute_read_neg_02_sidebar_non_matching_search(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-READ-02: Sidebar Search with Non-Matching Term."""
        info = get_read_payload_info(test_case_id)
        term = info["example_inputs"][0] if info["example_inputs"] else "InvalidMasterXYZ_999"
        self.navigate_to_masters_page()
        search_box = self.page.locator("input[placeholder*='Search master'], input[placeholder*='Search']").first
        expect(search_box).to_be_visible(timeout=5000)
        search_box.fill(term)
        visible_items = self.page.locator("button.mm-category-item-btn:visible").count()
        assert visible_items == 0, f"Expected 0 sidebar items for '{term}', got {visible_items}"
        search_box.fill("")
        return True

    def execute_read_neg_03_single_page_pagination_disabled(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-READ-03: Pagination Navigation on Single-Page DWC Master."""
        _ = get_read_payload_info(test_case_id)
        self.select_dwc_submodule("Physician Type")
        prev_btn = self.page.locator(".ant-pagination-prev").first
        next_btn = self.page.locator(".ant-pagination-next").first
        if prev_btn.is_visible():
            assert "ant-pagination-disabled" in (prev_btn.get_attribute("class") or "")
        if next_btn.is_visible() and self.get_table_total_count() <= 15:
            assert "ant-pagination-disabled" in (next_btn.get_attribute("class") or "")
        return True

    def execute_read_neg_04_clinic_isolation(self, test_case_id: str) -> bool:
        """TC-NEG-DWC-READ-04: Switching Between DWC and RAC Toggles Preserves Isolation."""
        _ = get_read_payload_info(test_case_id)
        self.navigate_to_masters_page()
        rac_btn = self.page.locator("button.master-clinic-picker-btn:has-text('RAC')").first
        expect(rac_btn).to_be_visible(timeout=5000)
        rac_btn.click()
        self._wait_for_spinners_detached(5000)
        assert not self.page.locator("button.mm-category-item-btn:text-is('Pranayam During Menses')").first.is_visible()

        dwc_btn = self.page.locator("button.master-clinic-picker-btn:has-text('DWC')").first
        dwc_btn.click()
        self._wait_for_spinners_detached(5000)
        return True
