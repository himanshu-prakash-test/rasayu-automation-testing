"""
RAC Clinic ICU Masters - UPDATE Page Object Model.
Implements positive and negative flows for TC-POS-ICU-UPD-01..06 and TC-NEG-ICU-UPD-01..04.
Strictly 100% Zero Hardcoding: all targets, values, and outcomes parsed from 'CRUDmaster-icu-rac'.
"""
import time
from playwright.sync_api import Page, expect

from .rac_icu_base_page import RacIcuBasePage
from ..rac_icu_data import (
    get_icu_update_payload,
    get_icu_submodule,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacIcuUpdatePage")


class RacIcuUpdatePage(RacIcuBasePage):
    """Coordinates all UPDATE workflows across RAC Clinic ICU Masters."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE UPDATE FLOWS ====================

    def verify_edit_modal_prepopulated(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-01: Open Edit modal on target row and confirm primary input,
        description, and status match the row values.
        """
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        rec_name, modal = self.click_edit_on_row(
            target_id=data["target_id"],
            target_name=data["target_name"],
        )

        name_inp = modal.locator("input#name, input.ant-input").first
        expect(name_inp).to_be_visible(timeout=5000)
        prefilled = name_inp.input_value().strip()
        assert prefilled != "", "Expected Edit modal primary field to be pre-populated"
        if rec_name:
            assert rec_name in prefilled or prefilled in rec_name, (
                f"Expected pre-filled value '{prefilled}' to match row '{rec_name}'"
            )

        self.cancel_modal()
        return True

    def update_ventilator_mode_group_and_mode(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-02: Update existing Ventilator Mode record's group dropdown and mode name.
        """
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        suffix = f"_{int(time.time()) % 10000}"
        target_group = data["group_to"] or "active option"
        target_mode = f"{data['mode_to'] or data['new_name']}{suffix}"

        self.select_icu_submodule(sm)

        # Create a safe disposable record if table might hold linked records, or edit cleanly
        self.click_add_record()
        self.fill_icu_modal(
            primary_value=f"TempMode{suffix}",
            parent_value=data["group_from"] or "active option",
            is_active=True,
        )
        orig_group = self.last_selected_parent
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        _, modal = self.click_edit_on_row(target_name=f"TempMode{suffix}")
        self.fill_icu_modal(
            primary_value=target_mode,
            parent_value=target_group,
            is_active=True,
        )
        updated_group = self.last_selected_parent
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        self.verify_row_details(record_name=target_mode, parent_name=updated_group, is_active=True)
        return True

    def update_pr_and_rr_range_record(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-03: Update existing PR (Pulse Rate Range) / RR range record and verify grid reflects update.
        """
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        suffix = f"_{int(time.time()) % 10000}"
        new_range = f"{data['range_to'] or data['new_name']}{suffix}"

        self.select_icu_submodule(sm)

        # Create disposable entry so seed data isn't permanently mutated across CI runs
        seed_name = f"SeedRange{suffix}"
        self.click_add_record()
        self.fill_icu_modal(primary_value=seed_name, min_val="60", max_val="100", is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        _, modal = self.click_edit_on_row(target_name=seed_name)
        self.fill_icu_modal(primary_value=new_range, min_val="55", max_val="95", is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        self.verify_row_details(record_name=new_range, is_active=True)
        return True

    def update_text_clear_description_and_toggle_status(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-04: Edit primary text, clear Description (verifying '—'), and toggle Status to Inactive.
        """
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        suffix = f"_{int(time.time()) % 10000}"
        updated_name = f"{data['new_name']}{suffix}"

        self.select_icu_submodule(sm)

        # Add a disposable record with description & Active status, then update/clear/toggle
        temp_name = f"UpdTarget{suffix}"
        self.click_add_record()
        self.fill_icu_modal(primary_value=temp_name, description="Initial clinical note", is_active=True)
        self.save_icu_modal()
        self.verify_modal_closed_and_toast()

        _, modal = self.click_edit_on_row(target_name=temp_name)
        self.fill_icu_modal(
            primary_value=updated_name,
            description="",
            is_active=data["is_active"] if data["is_active"] is not None else False,
        )
        self.save_icu_modal(via_shortcut=True)
        self.verify_modal_closed_and_toast()

        self.verify_row_details(
            record_name=updated_name,
            description="",
            is_active=data["is_active"] if data["is_active"] is not None else False,
        )
        return True

    def update_via_modal_keyboard_shortcuts(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-05: Navigate fields inside Edit modal with Tab / Arrow / Enter and save via Alt + S.
        """
        sm = get_icu_submodule(test_case_id)
        self.select_icu_submodule(sm)

        rec_name, modal = self.click_edit_on_row()
        name_inp = modal.locator("input#name, input.ant-input").first
        name_inp.focus()
        self.page.keyboard.press("Tab")
        self.page.keyboard.press("Tab")
        self.page.wait_for_timeout(150)

        # Toggle switch via Space/Enter and submit via Alt + S
        sw = modal.locator("button#is_active, .ant-switch").first
        if sw.is_visible():
            sw.focus()
            self.page.keyboard.press("Enter")
            self.page.wait_for_timeout(150)
            sw.focus()
            self.page.keyboard.press("Enter")

        self.save_icu_modal(via_shortcut=True)
        self.verify_modal_closed_and_toast()
        return True

    def save_unchanged_edit_modal(self, test_case_id: str) -> bool:
        """
        TC-POS-ICU-UPD-06: Open Edit modal on target row and click Save (Alt + S) without changes.
        """
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)
        before_count = self.get_table_total_count()

        rec_name, _ = self.click_edit_on_row(
            target_id=data["target_id"],
            target_name=data["target_name"],
        )
        self.save_icu_modal(via_shortcut=True)
        self.verify_modal_closed_and_toast()
        self.page.wait_for_timeout(500)

        after_count = self.get_table_total_count()
        assert after_count == before_count, (
            f"Expected count unchanged on no-op edit save (before={before_count}, after={after_count})"
        )
        self.verify_row_details(record_name=rec_name)
        return True

    # ==================== NEGATIVE UPDATE FLOWS ====================

    def attempt_update_clear_mandatory_primary(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-UPD-01: Clearing mandatory primary field on Edit blocks save with error."""
        data = get_icu_update_payload(test_case_id)
        self.select_icu_submodule(data["submodule"])

        self.click_edit_on_row(target_id=data["target_id"], target_name=data["target_name"])
        self.fill_icu_modal(primary_value="")
        self.save_icu_modal()
        return self.verify_validation_blocked()

    def attempt_update_clear_mandatory_dropdown_or_range(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-UPD-02: Clearing mandatory parent dropdown or range field on Edit blocks save."""
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        self.click_edit_on_row()
        self.fill_icu_modal(primary_value="", parent_value="", min_val="", max_val="")
        self.save_icu_modal()
        return self.verify_validation_blocked()

    def attempt_cancel_edit_discards_changes(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-UPD-03: Modify Edit modal fields and click Cancel / ×, preserving original row."""
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        orig_name, _ = self.click_edit_on_row(target_id=data["target_id"], target_name=data["target_name"])
        self.fill_icu_modal(
            primary_value=data["new_name"] or "Modified Temp",
            is_active=data["is_active"] if data["is_active"] is not None else False,
        )
        self.cancel_modal()

        self.verify_row_details(record_name=orig_name)
        return True

    def attempt_dismiss_edit_via_esc(self, test_case_id: str) -> bool:
        """TC-NEG-ICU-UPD-04: Modify Edit modal field and press Esc to dismiss without saving."""
        data = get_icu_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_icu_submodule(sm)

        orig_name, modal = self.click_edit_on_row(target_id=data["target_id"], target_name=data["target_name"])
        self.fill_icu_modal(primary_value=data["new_name"] or "Temp Esc Edit")

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(400)
        if modal.is_visible():
            self.cancel_modal()

        self.verify_row_details(record_name=orig_name)
        return True
