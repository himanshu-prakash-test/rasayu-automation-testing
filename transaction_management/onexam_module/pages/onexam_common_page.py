"""
On Examination Common Page Object.
Handles patient directory navigation, On Examination list view,
visit selection, filtering, and summary column assertions.
"""
import re
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.base.base_page import BasePage
    from shared_tools.utils.logger import get_logger
    from shared_tools.utils.env_config import config
    from transaction_management.baseline_module.pages.baseline_common_page import BaselinePage
except ImportError:
    from base.base_page import BasePage
    from utils.logger import get_logger
    from utils.env_config import config
    from ...baseline_module.pages.baseline_common_page import BaselinePage

logger = get_logger("OnExamCommonPage")


class OnExamListPage(BasePage):
    """Page Object for the On Examination list view under a patient workspace."""

    def __init__(self, page: Page):
        super().__init__(page, context_name="OnExamListPage")
        self.baseline_page = BaselinePage(page)

    @property
    def onexam_tab_button(self) -> Locator:
        return self.page.locator("button:has-text('OnExam'), a:has-text('OnExam'), .ant-tabs-tab:has-text('OnExam')").first

    @property
    def baseline_tab_button(self) -> Locator:
        return self.page.locator("button:has-text('Baseline'), a:has-text('Baseline')").first

    @property
    def search_input(self) -> Locator:
        return self.page.locator("input[placeholder*='Search'], input[type='search'], .on-exam-search input").first

    @property
    def visit_rows(self) -> Locator:
        return self.page.locator(".ant-table-tbody tr.ant-table-row")

    @property
    def global_history_button(self) -> Locator:
        return self.page.locator("button:has-text('History')").first

    @property
    def table_headers(self) -> Locator:
        return self.page.locator(".ant-table-thead th, table th")

    @property
    def pagination(self) -> Locator:
        return self.page.locator(".ant-pagination").first

    def open_onexam_workspace(self, patient_id: Optional[str] = None) -> str:
        """
        Ensures user is in an active, editable patient workspace and on the On Examination list view.
        Returns the confirmed patient ID.
        """
        # Ensure we are on an active, editable patient profile
        active_pid = self.baseline_page.open_baseline_workspace(patient_id)
        
        # Click OnExam tab button if not already on /on-exam
        if "/on-exam" not in self.page.url:
            self.logger.info("Switching to 'OnExam' clinical tab...")
            expect(self.onexam_tab_button).to_be_visible(timeout=10000)
            self.onexam_tab_button.click()
            self.page.wait_for_timeout(500)

        # Wait for table to render
        try:
            expect(self.page.locator(".ant-table-tbody, text='On Examination'").first).to_be_visible(timeout=10000)
        except Exception:
            pass

        self.logger.info(f"On Examination workspace active for patient '{active_pid}' at: {self.page.url}")
        return active_pid

    def open_first_unpopulated_visit(self) -> str:
        """
        Finds the first unpopulated visit row in the table (where summary vitals show '—')
        and clicks it to open the 14-section detail view.
        Returns the visit number (e.g. '#44').
        """
        self.logger.info("Scanning On Examination list for first unpopulated (—) visit row...")
        rows = self.visit_rows.all()
        for idx, row in enumerate(rows):
            text = row.inner_text()
            # If row has dashes '—' in vitals summary columns
            if "—" in text:
                visit_no_match = re.search(r"#\d+", text)
                visit_no = visit_no_match.group(0) if visit_no_match else f"Row {idx}"
                self.logger.info(f"Found unpopulated visit row: '{visit_no}'. Clicking to open...")
                row.click()
                self.page.wait_for_timeout(1000)
                return visit_no

        # If none unpopulated, open the first row
        if rows:
            first_text = rows[0].inner_text()
            visit_no_match = re.search(r"#\d+", first_text)
            visit_no = visit_no_match.group(0) if visit_no_match else "#1"
            self.logger.info(f"Opening first available visit row: '{visit_no}'")
            rows[0].click()
            self.page.wait_for_timeout(1000)
            return visit_no

        raise RuntimeError("No visit rows found in On Examination list view!")

    def open_visit_by_number(self, visit_no: str) -> None:
        """Opens a specific visit row by number e.g. '#44'."""
        self.logger.info(f"Locating and opening visit row: '{visit_no}'...")
        clean_no = visit_no if visit_no.startswith("#") else f"#{visit_no}"
        row = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{clean_no}')").first
        expect(row).to_be_visible(timeout=10000)
        row.click()
        self.page.wait_for_timeout(1000)

    def search_visit(self, query: str) -> None:
        """Searches the visit table by search bar."""
        self.logger.info(f"Searching OnExam list for: '{query}'")
        if self.search_input.is_visible():
            self.safe_fill(self.search_input, query, "OnExam Search Input")
            self.search_input.press("Enter")
            self.page.wait_for_timeout(400)

    def select_year_filter_pill(self, year: str) -> None:
        """Clicks a year filter pill (e.g. '2026', 'All dates')."""
        self.logger.info(f"Selecting date/year filter pill: '{year}'")
        pill = self.page.locator(f"button:has-text('{year}'), .ant-radio-button-wrapper:has-text('{year}')").first
        if pill.is_visible():
            pill.click()
            self.page.wait_for_timeout(400)

    def verify_list_summary_columns(self) -> List[str]:
        """Returns the inner texts of all list view table headers."""
        return [th.strip() for th in self.table_headers.all_inner_texts() if th.strip()]

    def verify_visit_row_values(self, visit_no: str, expected_dict: Dict[str, str]) -> None:
        """
        Cross-validates persisted OnExam vitals in list summary table against expected values.
        """
        self.logger.info(f"Verifying summary table values for visit '{visit_no}': {expected_dict}")
        row = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{visit_no}')").first
        expect(row).to_be_visible(timeout=10000)
        row_text = row.inner_text()
        for k, expected_v in expected_dict.items():
            if expected_v and expected_v != "—":
                assert expected_v in row_text, f"Expected '{k}={expected_v}' not found in row summary: '{row_text}'"

    def open_global_history(self) -> None:
        """Opens the global On Examination History modal."""
        self.logger.info("Opening Global On Examination History modal...")
        if self.global_history_button.is_visible():
            self.global_history_button.click()
            self.page.wait_for_timeout(500)
            expect(self.page.locator(".ant-modal, .ant-drawer").first).to_be_visible(timeout=8000)

    def close_history_modal(self) -> None:
        """Closes any open history modal."""
        close_btn = self.page.locator(".ant-modal-close, button:has-text('Close')").first
        if close_btn.is_visible():
            close_btn.click()
            self.page.wait_for_timeout(300)
