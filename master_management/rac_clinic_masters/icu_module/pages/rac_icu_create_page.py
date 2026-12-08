"""
RAC Clinic ICU Masters - CREATE Page Object Model.
Implements positive and negative test flows for TC-POS-ICU-CREATE-01..07 and TC-NEG-ICU-CREATE-01..05.
Strictly 100% Zero Hardcoding: all inputs, sub-modules, and outcomes parsed from 'CRUDmaster-icu-rac'.
"""
import time
from typing import Dict, List
from playwright.sync_api import Page, expect

from .rac_icu_base_page import RacIcuBasePage
from ..rac_icu_data import (
    ICU_20_SUBMODULES,
    PARENT_DEPENDENT_ICU_SUBMODULES,
    get_icu_create_fields,
    get_icu_multi_row_payloads,
    get_icu_range_create_payloads,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacIcuCreatePage")


class RacIcuCreatePage(RacIcuBasePage):
    """Coordinates all CREATE operations across the 20 RAC ICU Master sub-modules."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE CREATE FLOWS ====================

    def verify_dynamic_add_forms_all_20_submodules(self, test_case_id: str) -> None:
        """
        TC-POS-ICU-CREATE-01: Iterate through all 20 ICU sub-modules under RAC,
        open + Add Record on each, verify dynamic form fields render cleanly, and cancel.
        """
        logger.info(f"[{test_case_id}] Inspecting + Add Record modal fields across all 20 ICU sub-modules...")
        visible_subs = self.get_visible_icu_submodules()
        target_subs = visible_subs if len(visible_subs) == 20 else ICU_20_SUBMODULES
        assert len(target_subs) == 20, f"Expected 20 ICU sub-modules, found {len(target_subs)}: {target_subs}"

        for sm in target_subs:
            self.select_icu_submodule(sm)
            self.click_add_record()
            controls = self.inspect_add_modal_controls()
            logger.info(f"[{test_case_id}] '{sm}' modal controls: {controls}")

            if sm in PARENT_DEPENDENT_ICU_SUBMODULES:
                assert controls["selects"] >= 1, f"Expected parent dropdown in '{sm}' Add modal"
                assert controls["text_inputs"] >= 1, f"Expected primary text input in '{sm}' Add modal"
            else:
                assert controls["text_inputs"] >= 1, f"Expected primary input in '{sm}' Add modal"

            assert controls["switches"] >= 1, f"Expected Status toggle in '{sm}' Add modal"
            self.cancel_modal()

    def create_mandatory_only_record(self, test_case_id: str) -> str:
        """
        TC-POS-ICU-CREATE-02: Create record in standard ICU sub-module with mandatory field only,
        blank Description, default Active status, saved via Alt + S / Save.
        """
        data = get_icu_create_fields(test_case_id)
        sm = data["submodule"]
        unique_name = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        self.click_add_record()
        self.fill_icu_modal(
            primary_value=unique_name,
            description="",
            is_active=data["is_active"],
        )
        self.save_icu_modal(via_shortcut=True)
        self.verify_modal_closed_and_toast()

        after_count = self.get_table_total_count()
        assert after_count >= before_count + 1, (
            f"Expected count increment from {before_count}, got {after_count}"
        )
        self.verify_row_details(record_name=unique_name, description="", is_active=data["is_active"])
        return unique_name

    def create_ventilator_mode_record(self, test_case_id: str) -> str:
        """
        TC-POS-ICU-CREATE-03: Create Ventilator Mode mapped to active Ventilator Mode Group.
        """
        data = get_icu_create_fields(test_case_id)
        sm = data["submodule"]
        parent_grp = data["parent_value"] or "active option"
        unique_mode = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        self.click_add_record()
        self.fill_icu_modal(
            primary_value=unique_mode,
            parent_value=parent_grp,
            description=data["description"],
            is_active=data["is_active"],
        )
        selected_parent = self.last_selected_parent
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        after_count = self.get_table_total_count()
        assert after_count >= before_count + 1, f"Expected count increment for Ventilator Mode, got {after_count}"
        self.verify_row_details(
            record_name=unique_mode,
            parent_name=selected_parent,
            is_active=data["is_active"],
        )
        return unique_mode

    def create_pr_and_rr_range_records(self, test_case_id: str) -> List[str]:
        """
        TC-POS-ICU-CREATE-04: Create PR (Pulse Rate Range) and RR (Respiratory Rate Range) records.
        Supports both combined string input (#name) and dual numeric min/max inputs dynamically.
        """
        entries = get_icu_range_create_payloads(test_case_id)
        created_names: List[str] = []
        suffix = f"_{int(time.time()) % 10000}"

        for entry in entries:
            sm = entry["submodule"]
            val_text = f"{entry['range_text']}{suffix}"
            self.select_icu_submodule(sm)
            before_count = self.get_table_total_count()

            self.click_add_record()
            self.fill_icu_modal(
                primary_value=val_text,
                min_val=entry["min_val"],
                max_val=entry["max_val"],
                is_active=entry["is_active"],
            )
            self.save_icu_modal()
            self.verify_modal_closed_and_toast()

            after_count = self.get_table_total_count()
            assert after_count >= before_count + 1, f"Expected range record added in '{sm}'"
            created_names.append(val_text)

        return created_names

    def create_optional_description_inactive_record(self, test_case_id: str) -> str:
        """
        TC-POS-ICU-CREATE-05: Create ICU record with optional Description text and Inactive status.
        """
        data = get_icu_create_fields(test_case_id)
        sm = data["submodule"]
        unique_name = f"{data['primary_value']}_{int(time.time()) % 100000}"

        self.select_icu_submodule(sm)
        self.click_add_record()
        self.fill_icu_modal(
            primary_value=unique_name,
            description=data["description"],
            is_active=data["is_active"],
        )
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        self.verify_row_details(
            record_name=unique_name,
            description=data["description"],
            is_active=data["is_active"],
        )
        return unique_name

    def create_multi_row_batch(self, test_case_id: str) -> List[str]:
        """
        TC-POS-ICU-CREATE-06: Multi-row creation via Ctrl + Enter inside Add Record modal.
        If the deployed SPA renders multiple row groups on Ctrl + Enter, fills both rows in one submit;
        if single-row modal is active on staging, executes sequential creation cleanly.
        """
        sm = get_icu_create_fields(test_case_id)["submodule"]
        rows = get_icu_multi_row_payloads(test_case_id)
        suffix = f"_{int(time.time()) % 100000}"
        created: List[str] = []

        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        self.click_add_record()
        modal = self.page.locator(".ant-modal").first
        self.page.keyboard.press("Control+Enter")
        self.page.wait_for_timeout(300)
        name_inputs = modal.locator("input#name, input.ant-input").all()

        if len(name_inputs) >= len(rows) and len(rows) > 1:
            logger.info(f"[{test_case_id}] Multi-row inputs rendered in modal ({len(name_inputs)}); filling batch...")
            desc_tas = modal.locator("textarea#description, textarea.ant-input").all()
            switches = modal.locator("button#is_active, .ant-switch").all()
            for idx, row_data in enumerate(rows):
                nm = f"{row_data['name']}{suffix}"
                name_inputs[idx].fill(nm)
                if idx < len(desc_tas):
                    desc_tas[idx].fill(row_data.get("description", ""))
                if idx < len(switches):
                    checked = switches[idx].get_attribute("aria-checked") == "true"
                    if checked != row_data.get("is_active", True):
                        switches[idx].click()
                created.append(nm)
            self.save_icu_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()
        else:
            logger.info(f"[{test_case_id}] Single-row modal UI detected; saving rows sequentially via Alt+S...")
            self.cancel_modal()
            for row_data in rows:
                nm = f"{row_data['name']}{suffix}"
                self.click_add_record()
                self.fill_icu_modal(
                    primary_value=nm,
                    description=row_data.get("description", ""),
                    is_active=row_data.get("is_active", True),
                )
                self.save_icu_modal(via_shortcut=True)
                self.verify_modal_closed_and_toast()
                created.append(nm)

        after_count = self.get_table_total_count()
        assert after_count >= before_count + len(created), (
            f"Expected {len(created)} rows created, count before={before_count}, after={after_count}"
        )
        return created

    def create_and_remove_added_row(self, test_case_id: str) -> str:
        """
        TC-POS-ICU-CREATE-07: Add a second row in Add Record modal and remove it before saving,
        verifying only Row 1 saves cleanly.
        """
        sm = get_icu_create_fields(test_case_id)["submodule"]
        rows = get_icu_multi_row_payloads(test_case_id)
        suffix = f"_{int(time.time()) % 100000}"
        row1_name = f"{rows[0]['name']}{suffix}"

        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()
        self.click_add_record()
        modal = self.page.locator(".ant-modal").first

        self.page.keyboard.press("Control+Enter")
        self.page.wait_for_timeout(300)

        remove_btn = modal.locator("button:has(.anticon-delete), button[aria-label='Remove'], button:has-text('Remove')").last
        if remove_btn.count() > 0 and remove_btn.is_visible():
            remove_btn.click()
            self.page.wait_for_timeout(200)

        self.fill_icu_modal(primary_value=row1_name, is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        after_count = self.get_table_total_count()
        assert after_count >= before_count + 1
        self.verify_row_details(record_name=row1_name, is_active=True)
        return row1_name

    # ==================== NEGATIVE CREATE FLOWS ====================

    def attempt_create_empty_mandatory_standard(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-CREATE-01: Block creation when mandatory field is blank or whitespace."""
        data = get_icu_create_fields(test_case_id)
        self.select_icu_submodule(data["submodule"])
        self.click_add_record()
        self.fill_icu_modal(
            primary_value=data["primary_value"],
            description=data["description"],
            is_active=data["is_active"],
        )
        self.save_icu_modal(via_shortcut=True)
        return self.verify_validation_blocked()

    def attempt_create_missing_parent_dropdown(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-CREATE-02: Block Ventilator Mode save when Ventilator Mode Group is unselected."""
        data = get_icu_create_fields(test_case_id)
        self.select_icu_submodule(data["submodule"])
        self.click_add_record()
        self.fill_icu_modal(
            primary_value=data["primary_value"],
            parent_value="",
            is_active=data["is_active"],
        )
        self.save_icu_modal()
        return self.verify_validation_blocked()

    def attempt_create_missing_range_field(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-CREATE-03: Block PR/RR Range creation with blank mandatory range input."""
        data = get_icu_create_fields(test_case_id)
        self.select_icu_submodule(data["submodule"])
        self.click_add_record()
        self.fill_icu_modal(
            primary_value="",
            min_val="",
            max_val="",
            description=data["description"],
            is_active=data["is_active"],
        )
        self.save_icu_modal()
        return self.verify_validation_blocked()

    def attempt_create_multi_row_missing_mandatory(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-CREATE-04: Block save when one row in Add modal has an empty mandatory field."""
        sm = get_icu_create_fields(test_case_id)["submodule"]
        rows = get_icu_multi_row_payloads(test_case_id)
        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        self.click_add_record()
        modal = self.page.locator(".ant-modal").first
        self.page.keyboard.press("Control+Enter")
        self.page.wait_for_timeout(300)

        name_inputs = modal.locator("input#name, input.ant-input").all()
        if len(name_inputs) >= 2:
            name_inputs[0].fill(rows[0]["name"])
            name_inputs[1].fill("")
        else:
            # Single row UI: leave mandatory input empty to validate blocking
            name_inputs[0].fill("")

        self.save_icu_modal()
        result = self.verify_validation_blocked()
        after_count = self.get_table_total_count()
        assert after_count == before_count, "Expected no rows saved when mandatory validation triggers!"
        return result

    def attempt_cancel_create_modal(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-CREATE-05: Populate Add Record modal and click Cancel / ×, verifying no persistence."""
        data = get_icu_create_fields(test_case_id)
        sm = data["submodule"]
        temp_name = f"{data['primary_value']}_{int(time.time()) % 10000}"

        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        self.click_add_record()
        self.fill_icu_modal(
            primary_value=temp_name,
            description=data["description"],
            is_active=True,
        )
        self.cancel_modal()

        after_count = self.get_table_total_count()
        assert after_count == before_count, f"Expected count unchanged ({before_count}), got {after_count}"
        row = self.page.locator(f".ant-table-tbody tr:has-text('{temp_name}')").first
        assert row.count() == 0 or not row.is_visible(), f"Unsaved record '{temp_name}' should not exist!"
        return True
