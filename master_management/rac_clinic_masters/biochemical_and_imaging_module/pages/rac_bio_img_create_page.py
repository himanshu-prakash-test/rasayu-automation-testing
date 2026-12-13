"""
RAC Clinic Masters - Biochemical & Imaging CREATE Page Object Model.
Implements positive & negative CREATE tests (TC-BIO-CREATE-POS-01..02, TC-IMG-CREATE-POS-01..04,
TC-BIO-CREATE-NEG-01..02, TC-IMG-CREATE-NEG-01..03) loaded dynamically from 'CRUDrac_bio_img'.
"""
import time
from typing import List, Tuple
from playwright.sync_api import Page

from .rac_bio_img_base_page import RacBioImgBasePage
from ..rac_bio_img_data import (
    get_bio_img_create_fields,
    get_bio_img_duplicate_inputs,
    get_bio_img_negative_cases,
    get_bio_img_submodule,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacBioImgCreatePage")


class RacBioImgCreatePage(RacBioImgBasePage):
    """Coordinates all CREATE workflows under RAC BIOCHEMICAL & IMAGING (10)."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE CREATE FLOWS ====================

    def create_standalone_biochemical_report(self, test_case_id: str) -> str:
        """TC-BIO-CREATE-POS-01: Create Biochemical Report with Name, Description & Status; verify save & cleanup."""
        data = get_bio_img_create_fields(test_case_id)
        sm = data["submodule"]
        unique_name = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_bio_img_submodule(sm)
        before_count = self.get_table_total_count()
        try:
            self.click_add_record()
            self.fill_bio_img_modal(
                primary_value=unique_name,
                description=data["description"],
                frequency_value=data["frequency"],
                is_active=data["is_active"],
            )
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1, f"Expected count increment from {before_count}, got {after_count}"
            self.verify_row_details([unique_name, "Active" if data["is_active"] else "Inactive"])
            return unique_name
        finally:
            self.cleanup_record(sm, unique_name)

    def create_dependent_biochemical_parameter(self, test_case_id: str) -> str:
        """TC-BIO-CREATE-POS-02: Create Biochemical Report Parameter linked to active parent report."""
        data = get_bio_img_create_fields(test_case_id)
        sm = data["submodule"]
        ts = int(time.time()) % 100000
        unique_param = f"{data['primary_value']}_{ts}"
        unique_code = f"QA_P_{ts}"

        self.select_bio_img_submodule(sm)
        before_count = self.get_table_total_count()
        try:
            self.click_add_record()
            selected = self.fill_bio_img_modal(
                primary_value=unique_param,
                code_value=unique_code,
                parent_value=data["parent_value"] or "active option",
                unit_value=data["unit"],
                value_type="Numeric",
                description=data["description"],
                is_active=data["is_active"],
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1, f"Expected count increment from {before_count}, got {after_count}"
            parent_lbl = selected.get("biochemical_report_master_id", "")
            self.verify_row_details([unique_param, parent_lbl, "Active"], search_query=unique_param)
            return unique_param
        finally:
            self.cleanup_record(sm, unique_param)

    def create_standalone_imaging_masters(self, test_case_id: str) -> List[Tuple[str, str]]:
        """TC-IMG-CREATE-POS-01: Create standalone Imaging Modality, Anatomy, Laterality, Abnormality, Location."""
        data = get_bio_img_create_fields(test_case_id)
        entries = data["entries"]
        assert len(entries) >= 3, f"Expected multiple standalone imaging entries in Excel payload, got {entries}"

        ts = int(time.time()) % 100000
        created: List[Tuple[str, str]] = []
        try:
            for idx, entry in enumerate(entries):
                sm = entry["submodule"]
                unique_name = f"{entry['name']}_{ts}_{idx}"
                self.select_bio_img_submodule(sm)
                before_count = self.get_table_total_count()

                self.click_add_record()
                self.fill_bio_img_modal(
                    primary_value=unique_name,
                    parent_value="active option" if sm in ("Imaging Abnormality", "Imaging Abnormality Location") else None,
                    frequency_value=data["frequency"],
                    description=data["description"],
                    is_active=data["is_active"],
                )
                self.save_modal()
                self.verify_modal_closed_and_toast()
                created.append((sm, unique_name))

                after_count = self.get_table_total_count()
                assert after_count >= before_count + 1, (
                    f"[{sm}] Expected count >= {before_count + 1}, got {after_count}"
                )
                self.verify_row_details([unique_name, "Active"])
            return created
        finally:
            for sm, name in reversed(created):
                self.cleanup_record(sm, name)

    def create_dependent_investigation_type(self, test_case_id: str) -> str:
        """TC-IMG-CREATE-POS-02: Create Imaging Investigation Type mapped to active parent Modality."""
        data = get_bio_img_create_fields(test_case_id)
        sm = data["submodule"]
        unique_name = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_bio_img_submodule(sm)
        before_count = self.get_table_total_count()
        try:
            self.click_add_record()
            selected = self.fill_bio_img_modal(
                primary_value=unique_name,
                parent_value=data["parent_value"] or "active option",
                description=data["description"],
                is_active=data["is_active"],
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1
            self.verify_row_details(
                [unique_name, selected.get("imaging_type_master_id", ""), "Active"],
                search_query=unique_name,
            )
            return unique_name
        finally:
            self.cleanup_record(sm, unique_name)

    def create_dependent_investigation_subtype(self, test_case_id: str) -> str:
        """TC-IMG-CREATE-POS-03: Create Imaging Investigation Subtype linked to Investigation Type."""
        data = get_bio_img_create_fields(test_case_id)
        sm = data["submodule"]
        unique_name = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_bio_img_submodule(sm)
        before_count = self.get_table_total_count()
        try:
            self.click_add_record()
            selected = self.fill_bio_img_modal(
                primary_value=unique_name,
                parent_value=data["parent_value"] or "active option",
                description=data["description"],
                is_active=data["is_active"],
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1
            self.verify_row_details(
                [unique_name, selected.get("imaging_investigation_type_master_id", ""), "Active"],
                search_query=unique_name,
            )
            return unique_name
        finally:
            self.cleanup_record(sm, unique_name)

    def create_disease_diagnostic_test_mapping(self, test_case_id: str) -> str:
        """TC-IMG-CREATE-POS-04: Map Biochemical Reports and Imaging Tests to an unmapped Disease Type."""
        data = get_bio_img_create_fields(test_case_id)
        sm = data["submodule"]
        self.select_bio_img_submodule(sm)

        # Find an active Disease option not already mapped on the grid so creation succeeds deterministically
        self.click_add_record()
        all_diseases = self.get_dropdown_options("disease_type_id")
        chosen_disease = ""
        try:
            # Prefer Excel disease only if it exists in live dropdown; otherwise test unmapped diseases present in dropdown
            candidates = []
            if data["parent_value"]:
                candidates.extend([d for d in all_diseases if data["parent_value"].lower() in d.lower()])
            candidates.extend([d for d in all_diseases if d not in candidates])

            self.cancel_modal()
            before_count = self.get_table_total_count()

            for cand in candidates[:12]:
                self.search_table(cand)
                already_exists = self.page.locator(
                    f".ant-table-tbody tr.ant-table-row td:nth-child(2):text-is('{cand}')"
                ).count() > 0
                if not already_exists:
                    chosen_disease = cand
                    break
            self.clear_table_search()
            assert chosen_disease, f"No unmapped Disease option found inside live dropdown: {all_diseases[:10]}"

            self.click_add_record()
            selected = self.fill_bio_img_modal(
                disease_value=chosen_disease,
                bio_report_value=data["bio_mapping"] or "active option",
                imaging_value=data["img_mapping"].split("/")[0].strip() if data["img_mapping"] else "active option",
                is_active=data["is_active"],
            )
            chosen_disease = selected.get("disease_type_id", chosen_disease)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1, f"Expected mapping count increment, got {after_count}"
            self.verify_row_details(
                [
                    chosen_disease,
                    selected.get("biochemical_report_ids", ""),
                    selected.get("imaging_investigation_ids", ""),
                    "Active",
                ],
                search_query=chosen_disease,
            )
            return chosen_disease
        finally:
            if chosen_disease:
                self.cleanup_record(sm, chosen_disease)

    # ==================== NEGATIVE CREATE FLOWS ====================

    def attempt_biochemical_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-BIO-CREATE-NEG-01: Blank Report Name / unselected Parent Report & Parameter Name blocked."""
        cases = get_bio_img_negative_cases(test_case_id)
        for case in cases:
            sm = case["submodule"]
            self.select_bio_img_submodule(sm)
            self.click_add_record()
            if sm == "Biochemical Report Parameter":
                self.fill_bio_img_modal(primary_value="", code_value="", parent_value="")
            else:
                self.fill_bio_img_modal(primary_value="", description="Validation Test")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_imaging_mandatory_empty(self, test_case_id: str) -> bool:
        """TC-IMG-CREATE-NEG-01: Empty Name / missing Parent Modality / missing Investigation Type blocked."""
        cases = get_bio_img_negative_cases(test_case_id)
        for case in cases:
            sm = case["submodule"]
            # Map standalone placeholder to an existing standalone Imaging Modality grid
            if sm == "Imaging Masters" or sm not in (
                "Imaging Investigation Type",
                "Imaging Investigation Subtype",
            ):
                sm = "Imaging Modality"
            self.select_bio_img_submodule(sm)
            self.click_add_record()
            self.fill_bio_img_modal(primary_value="", code_value="", parent_value="")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
        return True

    def attempt_biochemical_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-BIO-CREATE-NEG-02: Duplicate Biochemical Report blocked regardless of casing or whitespace."""
        info = get_bio_img_duplicate_inputs(test_case_id)
        sm = info["submodule"]
        self.select_bio_img_submodule(sm)

        # Read an actual existing active record from row 1 or create disposable seed record cleanly
        existing_name = f"QA_DupBioSeed_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_bio_img_modal(primary_value=existing_name, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            test_variants = [existing_name, existing_name.lower(), f" {existing_name} "]
            for variant in test_variants:
                self.click_add_record()
                self.fill_bio_img_modal(primary_value=variant, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record(sm, existing_name)

    def attempt_imaging_duplicate_blocked(self, test_case_id: str) -> bool:
        """TC-IMG-CREATE-NEG-02: Duplicate Imaging record blocked for lowercase & trimmed variants."""
        info = get_bio_img_duplicate_inputs(test_case_id)
        sm = info["submodule"]
        self.select_bio_img_submodule(sm)

        ts = int(time.time()) % 100000
        seed_name = f"QA_DupImg_{ts}"
        seed_code = f"QA_DUP_{ts}"
        self.click_add_record()
        self.fill_bio_img_modal(primary_value=seed_name, code_value=seed_code, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            for variant in [seed_name.lower(), f" {seed_name} ", seed_name.upper()]:
                self.click_add_record()
                self.fill_bio_img_modal(primary_value=variant, code_value=seed_code, is_active=True)
                self.save_modal()
                self.verify_validation_blocked(close_after=True)
            return True
        finally:
            self.cleanup_record(sm, seed_name)

    def attempt_duplicate_disease_mapping_blocked(self, test_case_id: str) -> bool:
        """
        TC-IMG-CREATE-NEG-03: Create a disposable Disease + Test mapping on an unmapped Disease,
        then attempt adding a second mapping for that same Disease and confirm duplicate rejection.
        """
        sm = get_bio_img_submodule(test_case_id)
        self.select_bio_img_submodule(sm)

        self.click_add_record()
        diseases = self.get_dropdown_options("disease_type_id")
        self.cancel_modal()

        target_disease = ""
        for cand in diseases[:12]:
            self.search_table(cand)
            if self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{cand}')").count() == 0:
                target_disease = cand
                break
        self.clear_table_search()
        assert target_disease, "Could not find unmapped Disease option for duplicate mapping check"

        try:
            # 1. Seed initial mapping for target_disease
            self.click_add_record()
            self.fill_bio_img_modal(
                disease_value=target_disease,
                bio_report_value="active option",
                imaging_value="active option",
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            # 2. Attempt duplicate mapping using exact same Disease Type
            self.click_add_record()
            self.fill_bio_img_modal(
                disease_value=target_disease,
                bio_report_value="active option",
                imaging_value="active option",
                is_active=True,
            )
            self.save_modal()
            return self.verify_validation_blocked(close_after=True)
        finally:
            self.cleanup_record(sm, target_disease)
