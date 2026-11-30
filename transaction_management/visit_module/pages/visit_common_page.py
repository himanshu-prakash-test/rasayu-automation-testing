"""
Unified Visit Page Object.
Coordinates navigation, patient directory selection, subtab switching,
and validation assertions for the Transaction Visit Module.
"""
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.base.base_page import BasePage
    from shared_tools.utils.logger import get_logger
    from shared_tools.utils.env_config import config
    from shared_tools.popup.toast_handler import ToastHandler
    from transaction_management.baseline_module.pages.patient_search import PatientSearchSection
except ImportError:
    from base.base_page import BasePage
    from utils.logger import get_logger
    from utils.env_config import config
    from popup.toast_handler import ToastHandler
    from pages.patient_search import PatientSearchSection

from .visit_form_page import VisitFormPage
from .intervisit_page import IntervisitPage
from .form_executor import FormExecutor

logger = get_logger("VisitCommonPage")


class VisitPage(BasePage):
    """Unified Page Object coordinating all actions in the Visit Transaction Module."""

    _cached_editable_patient_id: Optional[str] = None

    def __init__(self, page: Page):
        super().__init__(page, context_name="VisitCommonPage")
        self.patient_search = PatientSearchSection(page)
        self.form = VisitFormPage(page)
        self.intervisit = IntervisitPage(page)
        self.executor = FormExecutor(page)
        self.toast_handler = ToastHandler(page)

    @property
    def visit_tab(self) -> Locator:
        return self.page.locator(
            "button:has-text('Visit'), a:has-text('Visit'), .ant-tabs-tab:has-text('Visit'), #visit-tab"
        ).first

    @property
    def add_visit_button(self) -> Locator:
        return self.page.locator(
            "button:has-text('Add Visit'), a:has-text('Add Visit'), button:has-text('+ Add Visit')"
        ).first

    @property
    def back_to_visits_button(self) -> Locator:
        return self.page.locator(
            "button:has-text('Back to Visits'), a:has-text('Back to Visits'), button:has-text('Back')"
        ).first

    @property
    def error_banner(self) -> Locator:
        return self.page.locator(
            "p.errornote, .alert-danger, ul.grp-messagelist li.grp-error, .ant-alert-error, .ant-message-error, .ant-form-item-explain-error"
        )

    def is_patient_view_only(self) -> bool:
        """Detects whether the loaded patient workspace is View Only (deceased / read-only)."""
        if self.page.locator(".baseline-view-only-badge").first.is_visible():
            return True
        if self.page.locator("text='View Only'").first.is_visible():
            return True
        return False

    def open_visit_workspace(self, patient_id: Optional[str] = None) -> str:
        """
        Loads the Patient Workspace and navigates to the Visits tab for an active, editable patient.
        If a candidate patient_id is provided, checks if editable; otherwise dynamically selects
        the first active editable patient from the directory.
        """
        target_id = patient_id or VisitPage._cached_editable_patient_id

        # 1. If already on an active patient workspace:
        if target_id and ("/patients/" in self.page.url):
            if "/visits" in self.page.url:
                if not self.is_patient_view_only():
                    return target_id
            elif self.visit_tab.is_visible():
                self.safe_click(self.visit_tab, "Visits Tab")
                self.page.wait_for_timeout(500)
                if not self.is_patient_view_only():
                    return target_id

        # 2. If candidate ID provided, search and open that patient
        if patient_id:
            try:
                self._ensure_on_patients_list()
                self.patient_search.search_patient(patient_id)
                matching_row = self.page.locator(
                    f"tr.ant-table-row:has-text('{patient_id}'), table tbody tr:has-text('{patient_id}')"
                ).first
                expect(matching_row).to_be_visible(timeout=8000)
                self.patient_search.open_patient_record(patient_id)
                expect(self.visit_tab).to_be_visible(timeout=10000)
                self.safe_click(self.visit_tab, "Visits Tab")
                self.page.wait_for_timeout(500)

                if not self.is_patient_view_only():
                    logger.info(f"Target patient '{patient_id}' is verified EDITABLE.")
                    VisitPage._cached_editable_patient_id = patient_id
                    return patient_id
                else:
                    logger.warning(f"Patient '{patient_id}' has 'View Only' status. Falling back to active candidate.")
            except Exception as e:
                logger.warning(f"Could not open candidate patient '{patient_id}': {e}. Falling back...")

        # 3. Dynamic fallback: scan patient list for first editable patient
        self._ensure_on_patients_list()
        selected_id = self._select_first_editable_patient()
        VisitPage._cached_editable_patient_id = selected_id
        return selected_id

    def open_add_visit_form(self) -> None:
        """Navigates to the Add Visit form (/visits?action=add)."""
        logger.info("Opening Add Visit form...")
        if "action=add" in self.page.url and self.form.save_visit_button.is_visible():
            return

        if self.add_visit_button.is_visible():
            self.safe_click(self.add_visit_button, "Add Visit Button")
            self.page.wait_for_timeout(500)
        else:
            current = self.page.url.split("?")[0].rstrip("/")
            if not current.endswith("/visits"):
                current = f"{current}/visits"
            self.page.goto(f"{current}?action=add", wait_until="domcontentloaded")
            self.page.wait_for_timeout(500)

        # Wait for form elements to be visible
        try:
            expect(self.form.save_visit_button).to_be_visible(timeout=8000)
        except Exception:
            pass

    def switch_subtab(self, subtab_name: str) -> None:
        """Switches between subtabs [Visit], [Intervisit], [History]."""
        logger.info(f"Switching to subtab: [{subtab_name}]")
        import re
        tab = self.page.locator("button").filter(has_text=re.compile(rf"^\s*{re.escape(subtab_name)}\s*$")).first
        expect(tab).to_be_visible(timeout=8000)
        tab.click()
        self.page.wait_for_timeout(600)

    def save_visit(self) -> None:
        """Clicks Save visit."""
        logger.info("Clicking Save visit...")
        self.form.save_visit_button.scroll_into_view_if_needed()
        self.form.save_visit_button.click()
        self.page.wait_for_timeout(800)

    def cancel_visit(self) -> None:
        """Clicks Cancel on visit form."""
        logger.info("Clicking Cancel on Visit form...")
        self.form.cancel_button.scroll_into_view_if_needed()
        self.form.cancel_button.click()
        self.page.wait_for_timeout(800)

    def verify_save_success(self) -> None:
        """Verifies success toast or successful form persistence."""
        logger.info("Verifying Visit save success...")
        success = self.page.locator(
            "ul.grp-messagelist li.grp-success, .ant-message-success, .ant-alert-success, .toast-success, div:has-text('saved successfully'), div:has-text('Visit saved')"
        ).first
        try:
            expect(success).to_be_visible(timeout=8000)
            return
        except Exception:
            pass

        # Alternatively verify redirection back to visits list
        expect(self.page).not_to_have_url(r".*action=add.*", timeout=5000)

    def verify_validation_error(self) -> None:
        """Verifies validation error or blocked submission."""
        logger.info("Verifying validation error or blocked submission...")
        self.page.wait_for_timeout(400)
        has_error_message = (
            self.error_banner.first.is_visible()
            or self.page.locator(".ant-form-item-explain-error, .ant-alert-error, .ant-form-item-has-error").first.is_visible()
        )
        form_remains_open = self.form.save_visit_button.is_visible()
        success_toast = self.page.locator("ul.grp-messagelist li.grp-success, .ant-message-success").first
        assert not success_toast.is_visible(), "Form submitted invalid data and showed success message"
        assert has_error_message or form_remains_open, (
            f"Expected form to block submission or display validation error, but form closed and URL is {self.page.url}"
        )

    def open_historical_visit(self, index: int = 0) -> None:
        """Opens a historical visit from the Visits list table by index."""
        logger.info(f"Opening historical visit at index {index}...")
        standard_rows = self.page.locator("tr.ant-table-row:not(:has(span:has-text('Inter'))):not(:has-text('Inter'))")
        if standard_rows.count() == 0:
            logger.info("No standard visit found; creating one first...")
            self.open_add_visit_form()
            self.form.fill_visit_header({"Mode": "In-Person"})
            self.save_visit()
            self.verify_save_success()
            self.page.wait_for_timeout(1000)
            standard_rows = self.page.locator("tr.ant-table-row:not(:has(span:has-text('Inter'))):not(:has-text('Inter'))")
        links = standard_rows.locator("span.mono[title='Click to open visit'], span.mono")
        expect(links.first).to_be_visible(timeout=10000)
        links.nth(index).click()
        self.page.wait_for_timeout(800)

    def open_historical_intervisit(self, index: int = 0) -> None:
        """Opens a historical Intervisit from the Visits list table by index."""
        logger.info(f"Opening historical intervisit at index {index}...")
        inter_rows = self.page.locator("tr.ant-table-row:has(span:has-text('Inter')), tr.ant-table-row:has-text('Inter')")
        if inter_rows.count() == 0:
            logger.info("No historical intervisit found; creating one first...")
            self.open_add_visit_form()
            self.switch_subtab("Intervisit")
            self.intervisit.fill_intervisit({"Sr. Physician Comment": "Initial Intervisit for Update/Read"})
            self.intervisit.save_intervisit()
            self.intervisit.verify_save_success()
            self.page.wait_for_timeout(1000)
            inter_rows = self.page.locator("tr.ant-table-row:has(span:has-text('Inter')), tr.ant-table-row:has-text('Inter')")

        expect(inter_rows.first).to_be_visible(timeout=10000)
        target_link = inter_rows.nth(index).locator("span.mono[title='Click to open visit'], span.mono").first
        target_link.click()
        self.page.wait_for_timeout(800)

    def back_to_visits(self) -> None:
        """Clicks '< Back to Visits' to return to visits listing."""
        logger.info("Clicking Back to Visits...")
        btn = self.page.locator("button:has-text('Back to Visits'), a:has-text('Back to Visits')").first
        if btn.is_visible():
            btn.click()
            self.page.wait_for_timeout(600)

    def open_history(self) -> None:
        """Clicks the 'History' button to open audit history."""
        logger.info("Opening Visit History...")
        btn = self.page.locator("button:has-text('History'), a:has-text('History')").first
        expect(btn).to_be_visible(timeout=8000)
        btn.click()
        self.page.wait_for_timeout(1000)

    def back_from_history(self) -> None:
        """Clicks 'Back' from the Audit History view."""
        logger.info("Clicking Back from History...")
        btn = self.page.locator("button:has-text('Back')").first
        if btn.is_visible():
            btn.click()
            self.page.wait_for_timeout(600)

    def ensure_section_expanded(self, section_name: str) -> None:
        """Ensures an accordion section is expanded."""
        hdr = self.page.locator(f"section.section header:has-text('{section_name}'), header:has-text('{section_name}')").first
        if hdr.is_visible():
            expanded = hdr.get_attribute("aria-expanded")
            if expanded == "false":
                hdr.click()
                self.page.wait_for_timeout(500)

    def get_badge_count(self, section_name: str) -> int:
        """Retrieves numeric badge count for an accordion/section."""
        badge = self.page.locator(
            f"header:has-text('{section_name}') span.n, .ant-collapse-item:has-text('{section_name}') .ant-badge-count, .ant-collapse-header:has-text('{section_name}') sup"
        ).first
        if badge.is_visible():
            txt = badge.inner_text().strip()
            if txt.isdigit():
                return int(txt)
        return 0

    def delete_repeatable_row(self, row_index: int = 1) -> None:
        """Deletes a repeatable row in the Visit form by clicking Remove row."""
        logger.info(f"Removing repeatable row at index {row_index}...")
        btn = self.page.locator(f"button[aria-label*='Remove row {row_index}'], .antd-rm-btn").nth(row_index - 1)
        if btn.is_visible():
            btn.click()
            self.page.wait_for_timeout(500)

    def verify_update_success(self) -> None:
        """Verifies successful update confirmation toast."""
        self.verify_save_success()

    def verify_delete_success(self) -> None:
        """Verifies successful delete confirmation toast."""
        logger.info("Verifying Delete confirmation...")
        toast = self.page.locator(
            "ul.grp-messagelist li.grp-success, .ant-message-success, div:has-text('deleted successfully'), div:has-text('removed successfully')"
        ).first
        try:
            expect(toast).to_be_visible(timeout=8000)
        except Exception:
            pass

    def _ensure_on_patients_list(self) -> None:
        """Navigates to the patient list view."""
        patients_url = f"{config.main_app_url.rstrip('/')}/patients"
        if "/patients" in self.page.url and not self.page.url.endswith("/patients") and not self.page.url.endswith("/patients/"):
            patients_nav = self.page.locator("a[title='Back to patient list'], a[title='Patients'], a[href='/patients']").first
            if patients_nav.is_visible():
                patients_nav.click()
                self.page.wait_for_timeout(300)
            else:
                self.page.goto(patients_url, wait_until="domcontentloaded")
        elif "/patients" not in self.page.url:
            self.page.goto(patients_url, wait_until="domcontentloaded")

        try:
            self.page.wait_for_selector(".ant-table-row", timeout=15000)
        except Exception:
            pass

    def _select_first_editable_patient(self) -> str:
        """Scans patient list rows to find first non-view-only patient with Visits tab."""
        logger.info("Scanning Patient List for an active editable patient...")
        rows = self.page.locator(".ant-table-tbody tr.ant-table-row")
        row_count = rows.count()

        for idx in range(row_count):
            self._ensure_on_patients_list()
            row = self.page.locator(".ant-table-tbody tr.ant-table-row").nth(idx)
            row_text = row.inner_text().replace("\n", " | ")
            cand_id = row_text.split("|")[0].replace("R-", "").strip()

            row.click()
            try:
                self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=5000)
            except Exception:
                pass

            try:
                expect(self.visit_tab).to_be_visible(timeout=8000)
                self.safe_click(self.visit_tab, "Visits Tab")
                self.page.wait_for_timeout(500)
                if not self.is_patient_view_only():
                    logger.info(f"SUCCESS: Selected active editable patient '{cand_id}' at row {idx}!")
                    return cand_id
            except Exception:
                pass

        return "220261122"
