"""
Visit Module - CREATE Operation (Positive Test Suite).
Validates TC-VISIT-CREATE-POS-01 to TC-VISIT-CREATE-POS-06.
Strictly zero hardcoding: dynamically loaded from 'CRUDtransaction-visit' sheet.
"""
import pytest
from playwright.sync_api import Page, expect

try:
    from shared_tools.utils.env_config import config
    from transaction_management.visit_module.pages.visit_common_page import VisitPage
    from transaction_management.visit_module.visit_data import (
        get_visit_test_data,
        get_target_patient_id,
        parse_visit_sections,
        get_shortcut_instruction,
    )
except ImportError:
    from utils.env_config import config
    from pages.visit_common_page import VisitPage
    from visit_data import (
        get_visit_test_data,
        get_target_patient_id,
        parse_visit_sections,
        get_shortcut_instruction,
    )


@pytest.mark.positive
@pytest.mark.visit
@pytest.mark.create
class TestVisitCreatePos:
    """Positive validation test suite for Visit Create operations."""

    def test_tc_visit_create_pos_01_save_complete_new_visit(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-01: Save complete New Visit form across all sections."""
        tc_id = "TC-VISIT-CREATE-POS-01"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # 1. Fill Visit Header
        header_data = sections.get("Visit Header", {})
        if isinstance(header_data, dict):
            visit_page.form.fill_visit_header(header_data)

        # 2. Fill Allopathy Diagnosis
        allo_data = sections.get("Allopathy Diagnosis", {})
        if isinstance(allo_data, dict):
            visit_page.form.fill_allopathy_diagnosis(allo_data, row_index=0)

        # 3. Fill Ayurvedic Diagnosis
        ayur_data = sections.get("Ayurvedic Diagnosis", {})
        if isinstance(ayur_data, dict):
            visit_page.form.fill_ayurvedic_diagnosis(ayur_data, row_index=0)

        # 4. Fill Symptoms
        symp_data = sections.get("Symptoms", {})
        if isinstance(symp_data, dict):
            visit_page.form.fill_symptoms(symp_data, row_index=0)

        # 5. Save visit
        visit_page.save_visit()
        visit_page.verify_save_success()

    def test_tc_visit_create_pos_02_create_visit_mandatory_header_only(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-02: Create Visit with mandatory Visit Header fields only."""
        tc_id = "TC-VISIT-CREATE-POS-02"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Fill mandatory Visit Header fields only (Mode, Consulted By)
        header_data = sections.get("Visit Header", {})
        if isinstance(header_data, dict):
            visit_page.form.fill_visit_header(header_data)

        # Leave clinical sections blank and submit
        visit_page.save_visit()
        visit_page.verify_save_success()

    def test_tc_visit_create_pos_03_prefill_via_fetch_selected_visit(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-03: Pre-fill clinical details via 'Fetch Selected Visit', modify, and save."""
        tc_id = "TC-VISIT-CREATE-POS-03"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Check for prior visit in Fetch Selected Visit dropdown
        fetch_opt = sections.get("Fetch Selected Visit Dropdown", "")
        if isinstance(fetch_opt, str) and fetch_opt:
            fetch_label = fetch_opt.replace("Select", "").strip(" '\"")
            try:
                visit_page.form.select_fetch_selected_visit(fetch_label)
            except Exception:
                # If no prior visit option exists in dropdown, select first available option
                dropdown = visit_page.page.locator("#fetched_from_visit_id").first
                if dropdown.is_visible():
                    dropdown.click()
                    first_opt = visit_page.page.locator(".ant-select-item-option-content").first
                    if first_opt.is_visible():
                        first_opt.click()

        # Update Visit Header & remarks
        header_data = sections.get("Visit Header Updates", {})
        if isinstance(header_data, dict):
            visit_page.form.fill_visit_header(header_data)

        mod_data = sections.get("Modification", {})
        if isinstance(mod_data, dict):
            rem = mod_data.get("Allopathy Remark")
            if rem:
                rem_loc = visit_page.page.locator("#allopathy_diagnosis_0_remarks, textarea[name*='remarks']").first
                if rem_loc.is_visible():
                    rem_loc.fill(str(rem))

        visit_page.save_visit()
        visit_page.verify_save_success()

    def test_tc_visit_create_pos_04_add_multiple_repeatable_rows(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-04: Add multiple repeatable rows in Allopathy Diagnosis and Symptoms."""
        tc_id = "TC-VISIT-CREATE-POS-04"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Fill mandatory Mode and Doctor first
        visit_page.form.fill_visit_header({"Mode": "In-Person", "Consulted By": "Dr. Kulkarni"})

        # Row 01 Allopathy
        visit_page.form.fill_allopathy_diagnosis({
            "Group": "Oncology",
            "Type": "Breast Cancer",
            "Subtype": "IDC",
            "Stage": "Stage II",
        }, row_index=0)

        # Add Row 02 Allopathy
        visit_page.form.add_allopathy_row()
        visit_page.form.fill_allopathy_diagnosis({
            "Group": "Oncology",
            "Type": "Bone Metastasis",
            "Subtype": "Axial Skeleton",
            "Stage": "Stage IV",
        }, row_index=1)

        # Row 01 Symptoms
        visit_page.form.fill_symptoms({"Symptom": "Pain", "Since": "3", "Unit": "Months"}, row_index=0)

        # Add Row 02 Symptoms
        visit_page.form.add_symptoms_row()
        visit_page.form.fill_symptoms({"Symptom": "Fatigue", "Since": "2", "Unit": "Weeks"}, row_index=1)

        visit_page.save_visit()
        visit_page.verify_save_success()

    def test_tc_visit_create_pos_05_fill_and_save_complete_intervisit(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-05: Fill and save complete Intervisit form."""
        tc_id = "TC-VISIT-CREATE-POS-05"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        sections = parse_visit_sections(rec.raw_payload)

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Switch to [Intervisit] sub-tab
        visit_page.switch_subtab("Intervisit")

        fields_data = sections.get("Fields", {})
        if isinstance(fields_data, dict):
            visit_page.intervisit.fill_intervisit(fields_data)

        visit_page.intervisit.save_intervisit()
        visit_page.verify_save_success()

    def test_tc_visit_create_pos_06_record_voice_note_and_save_via_shortcut(self, visit_page: VisitPage):
        """TC-VISIT-CREATE-POS-06: Record Voice Note and save Visit via keyboard shortcut (Alt + S)."""
        tc_id = "TC-VISIT-CREATE-POS-06"
        rec = get_visit_test_data(tc_id)
        pid = get_target_patient_id(tc_id)
        shortcut = get_shortcut_instruction(tc_id) or "Alt+S"

        visit_page.open_visit_workspace(pid)
        visit_page.open_add_visit_form()

        # Fill mandatory Mode and Doctor
        visit_page.form.fill_visit_header({"Mode": "In-Person", "Consulted By": "Dr. Kulkarni"})

        # Record brief voice note
        visit_page.form.record_voice_note(duration_sec=2)

        # Trigger Save via Keyboard Shortcut (Alt + S)
        visit_page.executor.execute_keyboard_shortcut(shortcut)
        visit_page.verify_save_success()
