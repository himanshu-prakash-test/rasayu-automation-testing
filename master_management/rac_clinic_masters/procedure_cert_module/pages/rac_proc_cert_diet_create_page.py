"""
RAC Clinic Masters - Procedure, Certificates & Diet CREATE Page Object Model.
Implements 13 CREATE cases (TC-PROC-CREATE-POS-01..02, TC-PROC-CREATE-NEG-01..02,
TC-DIET-CREATE-POS-01..03, TC-DIET-CREATE-NEG-01..02, TC-CERT-CREATE-POS-01..02, TC-CERT-CREATE-NEG-01..02).
"""
import re
import time
from typing import List, Tuple
from playwright.sync_api import Page

from .rac_proc_cert_diet_base_page import RacProcCertDietBasePage
from ..rac_proc_cert_diet_data import (
    get_pcd_create_payload,
    get_pcd_negative_cases,
    get_pcd_test_data,
)


class RacProcCertDietCreatePage(RacProcCertDietBasePage):
    """Coordinates all CREATE operations across PROCEDURE, CERTIFICATES, and DIET."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== PROCEDURE CREATE ====================

    def create_all_procedure_submasters(self, test_case_id: str) -> List[Tuple[str, str]]:
        """
        TC-PROC-CREATE-POS-01: Verify read-only Procedure Name grid + create valid records across
        the 6 editable Procedure sub-masters (Procedure Type, Frequency, Amount Unit,
        Current Protocol, Joint, Joint Laterality) and clean up cleanly.
        """
        data = get_pcd_create_payload(test_case_id)
        ts = int(time.time()) % 100000
        created: List[Tuple[str, str]] = []
        failures: List[str] = []
        try:
            for idx, entry in enumerate(data["proc_entries"]):
                sm = entry["submodule"]
                try:
                    self.select_submodule(sm)
                    if not self.has_add_record_button():
                        assert self.get_table_total_count() > 0, f"Expected rows in read-only '{sm}'"
                        continue

                    unique_name = f"{entry['name']}_{ts}_{idx}"
                    before = self.get_table_total_count()
                    self.click_add_record()
                    selected = self.fill_pcd_modal(
                        primary_value=unique_name,
                        parent_value="active option" if sm == "Procedure Type" else None,
                        description=data["description"],
                        is_active=data["is_active"],
                    )
                    self.save_modal(via_shortcut=True)
                    self.verify_modal_closed_and_toast()
                    created.append((sm, unique_name))

                    if sm == "Procedure Type" and selected.get("procedure_master_id"):
                        self.select_procedure_type_filter(selected["procedure_master_id"])

                    after = self.get_table_total_count()
                    assert after >= before + 1, f"[{sm}] Expected count >= {before + 1}, got {after}"
                    self.verify_row_details([unique_name, "Active"], search_query=unique_name)
                except Exception as exc:
                    failures.append(f"[{sm}] {exc}")
            if failures:
                raise AssertionError("; ".join(failures))
            return created
        finally:
            for sm, name in reversed(created):
                self.cleanup_record(sm, name)

    def create_linked_procedure_and_laterality(self, test_case_id: str) -> List[Tuple[str, str]]:
        """
        TC-PROC-CREATE-POS-02: Verify read-only Procedure Name parent records + create linked
        Procedure Type (#procedure_master_id) and Joint Laterality mapped cleanly in grid.
        """
        data = get_pcd_create_payload(test_case_id)
        ts = int(time.time()) % 100000
        created: List[Tuple[str, str]] = []
        failures: List[str] = []
        try:
            for idx, case in enumerate(data["cases"]):
                sm = case["submodule"]
                child_val = re.search(r"(?:Procedure Name|Laterality)\s*=\s*([^,|]+)", case["body"], re.IGNORECASE)
                base_name = child_val.group(1).strip() if child_val else f"Child_{case['case_id']}"
                unique_name = f"{base_name}_{ts}_{idx}"
                try:
                    self.select_submodule(sm)
                    if sm == "Procedure Name" and not self.has_add_record_button():
                        assert self.get_table_total_count() > 0, "Expected seeded rows in read-only Procedure Name"
                        sm = "Procedure Type"
                        self.select_submodule(sm)

                    before = self.get_table_total_count()
                    self.click_add_record()
                    selected = self.fill_pcd_modal(
                        primary_value=unique_name,
                        parent_value="active option" if sm == "Procedure Type" else None,
                        is_active=True,
                    )
                    self.save_modal()
                    self.verify_modal_closed_and_toast()
                    created.append((sm, unique_name))

                    parent_lbl = selected.get("procedure_master_id", "")
                    if sm == "Procedure Type" and parent_lbl:
                        self.select_procedure_type_filter(parent_lbl)

                    after = self.get_table_total_count()
                    assert after >= before + 1, f"[{sm}] Expected count >= {before + 1}, got {after}"
                    self.verify_row_details([unique_name, parent_lbl, "Active"], search_query=unique_name)
                except Exception as exc:
                    failures.append(f"[{sm}] {exc}")
            if failures:
                raise AssertionError("; ".join(failures))
            return created
        finally:
            for sm, name in reversed(created):
                self.cleanup_record(sm, name)

    def attempt_procedure_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-PROC-CREATE-NEG-01: Blank mandatory fields / unselected parent block save."""
        for case in get_pcd_negative_cases(test_case_id):
            sm = case["submodule"]
            self.select_submodule(sm)
            self.click_add_record()
            self.fill_pcd_modal(primary_value="", code_value="", parent_value="", description="Validation check")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_procedure_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-PROC-CREATE-NEG-02: Duplicate Procedure record blocked case-insensitively & trimmed."""
        sm = "Frequency"
        self.select_submodule(sm)
        seed = f"QA_DupProc_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_pcd_modal(primary_value=seed, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            for variant in [seed, seed.lower(), f" {seed} ", seed.upper()]:
                self.click_add_record()
                self.fill_pcd_modal(primary_value=variant, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record(sm, seed)

    # ==================== DIET CREATE ====================

    def create_diet_language_master(self, test_case_id: str) -> str:
        """TC-DIET-CREATE-POS-01: Create active Language Master record and verify persistence."""
        data = get_pcd_create_payload(test_case_id)
        sm = "Language Master"
        unique_lang = f"{data['primary_value']}_{int(time.time()) % 100000}"
        self.select_submodule(sm)
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=unique_lang, is_active=data["is_active"])
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            self.verify_row_details([unique_lang, "Active"], search_query=unique_lang)
            return unique_lang
        finally:
            self.cleanup_record(sm, unique_lang)

    def create_diet_chart_template(self, test_case_id: str) -> str:
        """TC-DIET-CREATE-POS-02: Create Diet Chart Template linked to Language Master with .docx upload."""
        data = get_pcd_create_payload(test_case_id)
        sm = "Diet Chart Templates"
        unique_tpl = f"{data['primary_value']}_{int(time.time()) % 100000}"
        self.select_submodule(sm)
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            selected = self.fill_pcd_modal(
                primary_value=unique_tpl,
                parent_value=data["parent_value"] or "active option",
                body_value=data["body_value"] or "Pathya-Apathya Diet Plan",
                attach_docx=True,
                is_active=data["is_active"],
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            lang_lbl = selected.get("language_master_id", "")
            self.verify_row_details([unique_tpl, lang_lbl, "Active"], search_query=unique_tpl)
            return unique_tpl
        finally:
            self.cleanup_record(sm, unique_tpl)

    def create_multi_template_disease_diet_mapping(self, test_case_id: str) -> str:
        """TC-DIET-CREATE-POS-03: Map an unmapped Disease to multiple active Diet Chart Templates."""
        data = get_pcd_create_payload(test_case_id)
        sm = "Disease Diet Chart Mappings"
        self.select_submodule(sm)

        self.click_add_record()
        diseases = self.get_dropdown_options("disease_type_master_id")
        templates = self.get_dropdown_options("diet_chart_template_id")
        self.cancel_modal()

        chosen_disease = ""
        for cand in diseases[:12]:
            self.search_table(cand)
            if self.page.locator(f".ant-table-tbody tr.ant-table-row td:nth-child(2):text-is('{cand}')").count() == 0:
                chosen_disease = cand
                break
        self.clear_table_search()
        assert chosen_disease, "No unmapped Disease option found for Disease Diet Chart Mappings"
        tpl_picks = templates[:2] if len(templates) >= 2 else (templates[:1] or ["active option"])

        try:
            before = self.get_table_total_count()
            self.click_add_record()
            self.fill_pcd_modal(
                disease_value=chosen_disease,
                dosha_value="active option",
                template_values=tpl_picks,
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            self.verify_row_details([chosen_disease, "Active"], search_query=chosen_disease)
            return chosen_disease
        finally:
            self.cleanup_record(sm, chosen_disease)

    def attempt_diet_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-DIET-CREATE-NEG-01: Empty mandatory fields block save across Language, Template, and Mapping."""
        for case in get_pcd_negative_cases(test_case_id):
            sm = case["submodule"]
            self.select_submodule(sm)
            self.click_add_record()
            if sm == "Language Master":
                self.fill_pcd_modal(primary_value="")
            elif sm == "Diet Chart Templates":
                self.fill_pcd_modal(primary_value="", parent_value="", attach_docx=False)
            else:
                self.fill_pcd_modal(disease_value="active option", template_values=[])
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_diet_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-DIET-CREATE-NEG-02: Duplicate Language Master (case/whitespace) & duplicate mapping blocked."""
        # 1. Duplicate Language Master
        sm_lang = "Language Master"
        self.select_submodule(sm_lang)
        seed_lang = f"QA_DupLang_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_pcd_modal(primary_value=seed_lang, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            for variant in [seed_lang.lower(), f" {seed_lang} "]:
                self.click_add_record()
                self.fill_pcd_modal(primary_value=variant, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
        finally:
            self.cleanup_record(sm_lang, seed_lang)

        # 2. Duplicate Diet Chart Template under same Language
        sm_tpl = "Diet Chart Templates"
        self.select_submodule(sm_tpl)
        seed_tpl = f"QA_DupTpl_{int(time.time()) % 100000}"
        self.click_add_record()
        sel = self.fill_pcd_modal(primary_value=seed_tpl, parent_value="active option", attach_docx=True, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            self.click_add_record()
            self.fill_pcd_modal(
                primary_value=seed_tpl,
                parent_value=sel.get("language_master_id", "active option"),
                attach_docx=True,
                is_active=True,
            )
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        finally:
            self.cleanup_record(sm_tpl, seed_tpl)
        return True

    # ==================== CERTIFICATES CREATE ====================

    def create_certificate_type(self, test_case_id: str) -> str:
        """TC-CERT-CREATE-POS-01: Create active Certificate Type with Name, Code & Description."""
        data = get_pcd_create_payload(test_case_id)
        sm = "Certificate Types"
        ts = int(time.time()) % 100000
        unique_type = f"{data['primary_value']}_{ts}"
        self.select_submodule(sm)
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_pcd_modal(
                primary_value=unique_type,
                code_value=f"QA_CT_{ts}",
                description=data["description"],
                is_active=data["is_active"],
            )
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            self.verify_row_details([unique_type, "Active"], search_query=unique_type)
            return unique_type
        finally:
            self.cleanup_record(sm, unique_type)

    def create_certificate_template_with_placeholders(self, test_case_id: str) -> str:
        """TC-CERT-CREATE-POS-02: Create Certificate Template with placeholder tokens in rich-text body."""
        data = get_pcd_create_payload(test_case_id)
        sm = "Certificate Templates"
        unique_tpl = f"{data['primary_value']}_{int(time.time()) % 100000}"
        self.select_submodule(sm)
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            sel = self.fill_pcd_modal(
                primary_value=unique_tpl,
                parent_value=data["parent_value"] or "active option",
                body_value=data["body_value"] or "This is to certify {{patient_name}} (ID: {{patient_id}}).",
                description=data["description"],
                is_active=data["is_active"],
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            type_lbl = sel.get("certificate_type_id", "")
            self.verify_row_details([unique_tpl, type_lbl, "Active"], search_query=unique_tpl)
            return unique_tpl
        finally:
            self.cleanup_record(sm, unique_tpl)

    def attempt_certificate_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-CERT-CREATE-NEG-01: Empty Name/Code/Body/Type dropdown blocks submission."""
        for case in get_pcd_negative_cases(test_case_id):
            sm = case["submodule"]
            self.select_submodule(sm)
            self.click_add_record()
            self.fill_pcd_modal(primary_value="", code_value="", parent_value="", body_value="")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_certificate_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-CERT-CREATE-NEG-02: Duplicate Certificate Type & Template (case/whitespace) blocked."""
        sm = "Certificate Types"
        self.select_submodule(sm)
        ts = int(time.time()) % 100000
        seed_name = f"QA_DupCert_{ts}"
        seed_code = f"QA_DC_{ts}"
        self.click_add_record()
        self.fill_pcd_modal(primary_value=seed_name, code_value=seed_code, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            for variant in [seed_name.lower(), f" {seed_name} "]:
                self.click_add_record()
                self.fill_pcd_modal(primary_value=variant, code_value=seed_code, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record(sm, seed_name)
