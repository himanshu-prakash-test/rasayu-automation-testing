"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires CREATE Page Object Model.
Implements all 12 CREATE cases across AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES.
"""
import time
from typing import List, Tuple
from playwright.sync_api import Page

from .rac_ayu_cc_ques_base_page import RacAyuCcQuesBasePage
from ..rac_ayu_cc_ques_data import get_acq_create_payload, get_acq_negative_cases


class RacAyuCcQuesCreatePage(RacAyuCcQuesBasePage):
    """Coordinates all CREATE operations across AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== AYURVEDIC CREATE ====================

    def create_line_of_treatment(self, test_case_id: str) -> str:
        """TC-AYU-CREATE-POS-01: Create valid Active Line of Treatment record and clean up."""
        data = get_acq_create_payload(test_case_id)
        sm = "Line of Treatment"
        unique_name = f"{data['primary_value'] or 'Shamana Chikitsa'}_{int(time.time()) % 100000}"
        self.select_submodule(sm, domain="AYURVEDIC")
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=unique_name, description=data["description"], is_active=data["is_active"])
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1, f"[{sm}] Expected count >= {before + 1}, got {after}"
            self.verify_row_details([unique_name, "Active"], search_query=unique_name)
            return unique_name
        finally:
            self.cleanup_record(sm, unique_name, domain="AYURVEDIC")

    def attempt_ayurvedic_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-AYU-CREATE-NEG-01: Block empty mandatory Line of Treatment name."""
        sm = "Line of Treatment"
        data = get_acq_create_payload(test_case_id)
        self.select_submodule(sm, domain="AYURVEDIC")
        self.click_add_record()
        self.fill_acq_modal(primary_value="", description=data["description"], is_active=True)
        self.save_modal(via_shortcut=True)
        return self.verify_validation_blocked(close_after=True)

    def attempt_ayurvedic_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-AYU-CREATE-NEG-02: Block exact, lowercase, and leading/trailing space duplicates."""
        sm = "Line of Treatment"
        seed = f"QA_AyuDup_{int(time.time()) % 100000}"
        self.select_submodule(sm, domain="AYURVEDIC")
        self.click_add_record()
        self.fill_acq_modal(primary_value=seed, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            for variant in [seed, seed.lower(), f" {seed} "]:
                self.click_add_record()
                self.fill_acq_modal(primary_value=variant, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record(sm, seed, domain="AYURVEDIC")
            self.cleanup_record(sm, seed.lower(), domain="AYURVEDIC")

    # ==================== CASE CLOSURE CREATE ====================

    def create_standalone_case_closure_submasters(self, test_case_id: str) -> List[Tuple[str, str]]:
        """TC-CC-CREATE-POS-01: Create records across all 5 standalone Case Closure sub-masters."""
        data = get_acq_create_payload(test_case_id)
        ts = int(time.time()) % 100000
        created: List[Tuple[str, str]] = []
        failures: List[str] = []
        try:
            for idx, entry in enumerate(data["cc_entries"]):
                sm = entry["submodule"]
                unique_name = f"{entry['name']}_{ts}_{idx}"
                try:
                    self.select_submodule(sm, domain="CASE CLOSURE")
                    before = self.get_table_total_count()
                    self.click_add_record()
                    self.fill_acq_modal(
                        primary_value=unique_name,
                        description=data["description"],
                        is_active=data["is_active"],
                    )
                    self.save_modal(via_shortcut=True)
                    self.verify_modal_closed_and_toast()
                    created.append((sm, unique_name))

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
                self.cleanup_record(sm, name, domain="CASE CLOSURE")

    def create_referral_subtype(self, test_case_id: str) -> str:
        """TC-CC-CREATE-POS-02: Create valid Active Referral Subtype record and clean up."""
        data = get_acq_create_payload(test_case_id)
        sm = "Referral Subtype"
        unique_name = f"{data['primary_value'] or 'Tertiary Oncology Center'}_{int(time.time()) % 100000}"
        self.select_submodule(sm, domain="CASE CLOSURE")
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=unique_name, description=data["description"], is_active=data["is_active"])
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1, f"[{sm}] Expected count >= {before + 1}, got {after}"
            self.verify_row_details([unique_name, "Active"], search_query=unique_name)
            return unique_name
        finally:
            self.cleanup_record(sm, unique_name, domain="CASE CLOSURE")

    def attempt_case_closure_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-CC-CREATE-NEG-01: Empty mandatory fields block save across Case Closure sub-masters."""
        for case in get_acq_negative_cases(test_case_id):
            sm = case["submodule"]
            self.select_submodule(sm, domain="CASE CLOSURE")
            self.click_add_record()
            self.fill_acq_modal(primary_value="", description="Validation check", is_active=True)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_case_closure_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-CC-CREATE-NEG-02: Duplicate exact, lowercase & whitespace blocked across Case Closure."""
        ts = int(time.time()) % 100000
        for sm in ["Place of Death", "Referral Subtype"]:
            seed = f"QA_CCDup_{ts}"
            self.select_submodule(sm, domain="CASE CLOSURE")
            self.click_add_record()
            self.fill_acq_modal(primary_value=seed, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            try:
                for variant in [seed, seed.lower(), f" {seed} "]:
                    self.click_add_record()
                    self.fill_acq_modal(primary_value=variant, is_active=True)
                    self.save_modal()
                    self.verify_validation_blocked(close_after=True)
            finally:
                self.cleanup_record(sm, seed, domain="CASE CLOSURE")
        return True

    # ==================== QUESTIONNAIRES CREATE ====================

    def create_questionnaire_code(self, test_case_id: str) -> str:
        """TC-QUES-CREATE-POS-01: Create Questionnaire Code and verify selectable in Mapping dropdown."""
        data = get_acq_create_payload(test_case_id)
        sm = "Questionnaire Codes"
        q_code = f"{data['code_value'] or 'QA-EORTC'}-{int(time.time()) % 10000}"[:28]
        self.select_submodule(sm, domain="QUESTIONNAIRES")
        before = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=q_code, is_active=data["is_active"])
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            self.verify_row_details([q_code, "Active"], search_query=q_code)

            self.select_submodule("Questionnaire Disease Mapping", domain="QUESTIONNAIRES")
            self.click_add_record()
            opts = self.get_dropdown_options("questionnaire_code_id")
            self.cancel_modal()
            assert any(q_code in o for o in opts), f"Created code '{q_code}' missing from Mapping dropdown!"
            return q_code
        finally:
            self.cleanup_record(sm, q_code, domain="QUESTIONNAIRES")

    def create_questionnaire_disease_mapping(self, test_case_id: str) -> str:
        """TC-QUES-CREATE-POS-02: Create active Code and map it to Disease(s) and Symptom."""
        ts = int(time.time()) % 100000
        q_code = f"QA-MAP-{ts}"
        self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=q_code, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            sm_map = "Questionnaire Disease Mapping"
            self.select_submodule(sm_map, domain="QUESTIONNAIRES")
            before = self.get_table_total_count()
            self.click_add_record()
            selected = self.fill_acq_modal(
                questionnaire_code=q_code,
                diseases=["active option"],
                symptoms=["active option"],
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after = self.get_table_total_count()
            assert after >= before + 1
            disease_lbl = selected.get("disease_type_ids", "")
            self.verify_row_details([q_code, disease_lbl, "Active"], search_query=q_code)
            return q_code
        finally:
            self.cleanup_record("Questionnaire Disease Mapping", q_code, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Codes", q_code, domain="QUESTIONNAIRES")

    def create_questionnaire_config_template(self, test_case_id: str) -> str:
        """TC-QUES-CREATE-POS-03: Create Questionnaire Code & publish Configuration Template via Designer."""
        data = get_acq_create_payload(test_case_id)
        ts = int(time.time()) % 100000
        q_code = f"QA-CFG-{ts}"
        tpl_title = f"{data['primary_value'] or 'Baseline QoL Template'}_{ts}"
        self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=q_code, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.select_submodule("Configuration Templates", domain="QUESTIONNAIRES")
            self.open_questionnaire_designer()
            self.fill_questionnaire_designer_modal(
                code=q_code,
                title=tpl_title,
                version="1.0",
                instructions=data["schema_json"] or '{"version": "3.0", "scoring": "linear_0_100"}',
                add_question=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.verify_row_details([q_code, tpl_title, "1 questions"], search_query=q_code)
            return q_code
        finally:
            self.cleanup_record("Questionnaire Codes", q_code, domain="QUESTIONNAIRES")

    def attempt_questionnaires_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-QUES-CREATE-NEG-01: Empty mandatory validation across Codes, Mapping & Config Templates."""
        for case in get_acq_negative_cases(test_case_id):
            sm = case["submodule"]
            self.select_submodule(sm, domain="QUESTIONNAIRES")
            if sm == "Configuration Templates":
                self.open_questionnaire_designer()
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            else:
                self.click_add_record()
                self.fill_acq_modal(code_value="")
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
        return True

    def attempt_questionnaires_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-QUES-CREATE-NEG-02: Duplicate Code & duplicate Disease Mapping validation."""
        ts = int(time.time()) % 100000
        q_code = f"QA-QDUP-{ts}"
        self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
        self.click_add_record()
        self.fill_acq_modal(code_value=q_code, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()
        try:
            for variant in [q_code.lower(), f" {q_code} "]:
                self.click_add_record()
                self.fill_acq_modal(code_value=variant, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)

            self.select_submodule("Questionnaire Disease Mapping", domain="QUESTIONNAIRES")
            self.click_add_record()
            self.fill_acq_modal(questionnaire_code=q_code, diseases=["active option"], is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_add_record()
            self.fill_acq_modal(questionnaire_code=q_code, diseases=["active option"], is_active=True)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record("Questionnaire Disease Mapping", q_code, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Codes", q_code, domain="QUESTIONNAIRES")
