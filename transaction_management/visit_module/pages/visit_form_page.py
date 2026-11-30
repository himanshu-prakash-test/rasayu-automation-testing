"""
Visit Form Page Object:
Handles Visit Header, Allopathy Diagnosis repeater, Ayurvedic Diagnosis,
Present Complaints & Symptoms repeater, and Voice Note recording.
"""
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, Locator, expect

try:
    from shared_tools.base.base_page import BasePage
    from shared_tools.utils.logger import get_logger
except ImportError:
    from base.base_page import BasePage
    from utils.logger import get_logger

from .form_executor import FormExecutor

logger = get_logger("VisitFormPage")


class VisitFormPage(BasePage):
    """Page actions and locators for the Add/Edit Visit Clinical Form."""

    def __init__(self, page: Page):
        super().__init__(page, context_name="VisitFormPage")
        self.executor = FormExecutor(page)

    # ---------- Visit Header Locators ----------
    @property
    def visit_no_input(self) -> Locator:
        return self.page.locator("#visit_no, [name='visit_no']").first

    @property
    def visit_date_input(self) -> Locator:
        return self.page.locator("input[placeholder*='YYYY-MM-DD'], #visit_date, [name='visit_date']").first

    @property
    def mode_of_consultation_select(self) -> Locator:
        return self.page.locator("#mode_of_consultation_id, [name='mode_of_consultation_id']").first

    @property
    def fetch_selected_visit_select(self) -> Locator:
        return self.page.locator("#fetched_from_visit_id, [name='fetched_from_visit_id']").first

    @property
    def consulted_by_select(self) -> Locator:
        return self.page.locator("#consulted_by, [name='consulted_by']").first

    @property
    def follow_up_by_select(self) -> Locator:
        return self.page.locator("#follow_up_by, [name='follow_up_by']").first

    # ---------- Form Action Buttons ----------
    @property
    def save_visit_button(self) -> Locator:
        return self.page.locator("button:has-text('Save visit'), button:has-text('Save')").first

    @property
    def cancel_button(self) -> Locator:
        return self.page.locator("button:has-text('Cancel')").first

    @property
    def record_voice_note_button(self) -> Locator:
        return self.page.locator("button:has-text('Record voice note')").first

    @property
    def stop_voice_note_button(self) -> Locator:
        return self.page.locator("button:has-text('Stop'), button:has-text('Stop recording')").first

    # ---------- Visit Header Actions ----------
    def fill_visit_header(self, data: Dict[str, Any]) -> None:
        """Fills Mode of Consultation, Consulted By, Follow-up By, and Visit Date."""
        logger.info(f"Filling Visit Header: {data}")

        # Mode of Consultation
        mode = data.get("Mode of Consultation") or data.get("Mode")
        if mode:
            self.executor.select_ant_dropdown("mode_of_consultation_id", mode)

        # Consulted By
        consulted = data.get("Consulted By")
        if consulted:
            self.executor.select_ant_dropdown("consulted_by", consulted)

        # Follow-up By
        follow_up = data.get("Follow-up By")
        if follow_up:
            self.executor.select_ant_dropdown("follow_up_by", follow_up)

        # Visit Date
        v_date = data.get("Visit Date") or data.get("Date")
        if v_date and self.visit_date_input.is_visible():
            self.visit_date_input.fill("")
            self.visit_date_input.fill(str(v_date))

    def select_fetch_selected_visit(self, visit_option: str) -> None:
        """Selects a prior visit from the 'Fetch Selected Visit' dropdown."""
        logger.info(f"Fetching clinical data from prior visit: '{visit_option}'")
        self.executor.select_ant_dropdown("fetched_from_visit_id", visit_option)
        # Allow pre-population data to hydrate the form
        self.page.wait_for_timeout(1000)

    # ---------- Allopathy Diagnosis Repeater ----------
    def fill_allopathy_diagnosis(self, data: Dict[str, Any], row_index: int = 0) -> None:
        """Fills Allopathy Diagnosis fields for the specified row index."""
        logger.info(f"Filling Allopathy Diagnosis (row {row_index}): {data}")

        # Group of Disease
        group = data.get("Group") or data.get("Group of Disease")
        if group:
            self.executor.select_ant_dropdown(f"allopathy_diagnosis_{row_index}_disease_group_id", group)

        # Type of Disease
        dtype = data.get("Type") or data.get("Type of Disease")
        if dtype:
            self.executor.select_ant_dropdown(f"allopathy_diagnosis_{row_index}_disease_type_id", dtype)

        # Subtype of Disease
        subtype = data.get("Subtype") or data.get("Subtype of Disease")
        if subtype:
            self.executor.select_ant_dropdown(f"allopathy_diagnosis_{row_index}_disease_subtype_id", subtype)

        # Stage of Disease
        stage = data.get("Stage") or data.get("Stage of Disease")
        if stage:
            self.executor.select_ant_dropdown(f"allopathy_diagnosis_{row_index}_disease_stage_id", stage)

        # Gradation / Grading
        gradation = data.get("Gradation") or data.get("Grading")
        if gradation:
            grad_id = f"allopathy_diagnosis_{row_index}_disease_grading_id"
            if not self.page.locator(f"#{grad_id}").is_visible() and self.page.locator(f"#allopathy_diagnosis_{row_index}_disease_gradation_id").is_visible():
                grad_id = f"allopathy_diagnosis_{row_index}_disease_gradation_id"
            try:
                self.executor.select_ant_dropdown(grad_id, gradation)
            except Exception as e:
                logger.warning(f"Could not select gradation '{gradation}': {e}")

        # Diagnosis Year
        year = data.get("Year") or data.get("Diagnosis Year")
        if year:
            y_loc = self.page.locator(
                f"#allopathy_diagnosis_{row_index}_diagnosis_year, [name*='diagnosis_year']"
            ).nth(row_index)
            if y_loc.is_visible():
                y_loc.fill(str(year))

        # Date of Diagnosis
        diag_date = data.get("Date") or data.get("Date of Diagnosis")
        if diag_date:
            d_loc = self.page.locator(
                f"#allopathy_diagnosis_{row_index}_date_of_diagnosis, [name*='date_of_diagnosis']"
            ).nth(row_index)
            if d_loc.is_visible():
                d_loc.fill(str(diag_date))

        # Remark
        remark = data.get("Remark") or data.get("Remarks")
        if remark:
            rem_loc = self.page.locator(
                f"#allopathy_diagnosis_{row_index}_remark, #allopathy_diagnosis_{row_index}_remarks, textarea[name*='remark']"
            ).first
            if rem_loc.is_visible():
                rem_loc.fill(str(remark))

    def add_allopathy_row(self) -> None:
        """Clicks the '+ Add' button in the Allopathy Diagnosis section."""
        logger.info("Adding new Allopathy Diagnosis row")
        add_btn = self.page.locator("section.section:has-text('Allopathy Diagnosis') button:has-text('Add'), .allopathy-diag-table button:has-text('Add'), button:has-text('Add')").first
        expect(add_btn).to_be_visible(timeout=8000)
        add_btn.click()
        self.page.wait_for_timeout(400)

    # ---------- Ayurvedic Diagnosis ----------
    def fill_ayurvedic_diagnosis(self, data: Dict[str, Any], row_index: int = 0) -> None:
        """Fills Ayurvedic Diagnosis fields for the specified row index."""
        logger.info(f"Filling Ayurvedic Diagnosis (row {row_index}): {data}")

        field_mapping = {
            "Nidan": f"ayurvedic_diagnosis_{row_index}_ayurvedic_nidan_id",
            "Avastha": f"ayurvedic_diagnosis_{row_index}_avastha_id",
            "Avayava": f"ayurvedic_diagnosis_{row_index}_avayava_drushti_id",
            "Srotas": f"ayurvedic_diagnosis_{row_index}_srotas_drushti_id",
            "Dosha": f"ayurvedic_diagnosis_{row_index}_dosha_drushti_id",
            "Dhatu": f"ayurvedic_diagnosis_{row_index}_dhatu_drushti_id",
            "Upadhatu": f"ayurvedic_diagnosis_{row_index}_upadhatu_drushti_id",
            "Mala": f"ayurvedic_diagnosis_{row_index}_mala_drushti_id",
            "Agni": f"ayurvedic_diagnosis_{row_index}_agni_vikriti_id",
            "Oja": f"ayurvedic_diagnosis_{row_index}_oja_vikriti_id",
        }

        for key, input_id in field_mapping.items():
            val = data.get(key)
            if val:
                try:
                    self.executor.select_ant_dropdown(input_id, val)
                except Exception as e:
                    logger.warning(f"Could not select {key}='{val}': {e}")

        # Remark
        remark = data.get("Remark")
        if remark:
            rem_loc = self.page.locator(
                f"#ayurvedic_diagnosis_{row_index}_remark, .ant-collapse-item:has-text('Ayurvedic') textarea"
            ).first
            if rem_loc.is_visible():
                rem_loc.fill(str(remark))

    # ---------- Present Complaints & Symptoms Repeater ----------
    def fill_symptoms(self, data: Dict[str, Any], row_index: int = 0) -> None:
        """Fills Present Complaints & Symptoms row if present on form."""
        logger.info(f"Filling Symptoms row {row_index}: {data}")

        s_loc = self.page.locator(f"#symptoms_{row_index}_symptom_id, input[placeholder*='Symptom']").first
        if not s_loc.is_visible():
            logger.info(f"Symptoms field #symptoms_{row_index}_symptom_id is not visible on current Add Visit form; skipping gracefully.")
            return

        symptom = data.get("Symptom")
        if symptom:
            try:
                self.executor.select_ant_dropdown(f"symptoms_{row_index}_symptom_id", symptom)
            except Exception:
                s_loc.fill(symptom)

        since = data.get("Since")
        if since:
            since_loc = self.page.locator(f"#symptoms_{row_index}_since, input[placeholder*='Since']").first
            if since_loc.is_visible():
                since_loc.fill(str(since))

        unit = data.get("Unit")
        if unit:
            try:
                self.executor.select_ant_dropdown(f"symptoms_{row_index}_unit_id", unit)
            except Exception:
                pass

        vas = data.get("VAS") or data.get("VAS Scale")
        if vas:
            vas_loc = self.page.locator(f"#symptoms_{row_index}_vas_scale, input[placeholder*='VAS']").first
            if vas_loc.is_visible():
                vas_loc.fill(str(vas))

        other = data.get("Other") or data.get("Other details")
        if other:
            other_loc = self.page.locator(f"#symptoms_{row_index}_other_details, textarea[placeholder*='Other']").first
            if other_loc.is_visible():
                other_loc.fill(str(other))

    def add_symptoms_row(self) -> None:
        """Clicks the '+ Add' button in the Present Complaints & Symptoms section if present."""
        logger.info("Adding new Symptoms row")
        btn = self.page.locator(".ant-collapse-item:has-text('Complaints') button:has-text('Add'), button:has-text('Add Symptom')").first
        if btn.is_visible():
            btn.click()
            self.page.wait_for_timeout(300)

    # ---------- Voice Note Recording ----------
    def record_voice_note(self, duration_sec: int = 2) -> None:
        """Clicks Record voice note, waits for recording duration, and clicks Stop."""
        logger.info(f"Recording voice note for {duration_sec}s...")
        if self.record_voice_note_button.is_visible():
            self.record_voice_note_button.click()
            self.page.wait_for_timeout(duration_sec * 1000)
            if self.stop_voice_note_button.is_visible():
                self.stop_voice_note_button.click()
                self.page.wait_for_timeout(500)
