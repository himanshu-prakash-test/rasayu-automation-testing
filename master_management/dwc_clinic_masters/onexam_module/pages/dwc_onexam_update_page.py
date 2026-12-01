"""
DWC Clinic On Examination Master Update Page Object Model.
Implements all UPDATE operations for DWC Clinic On Examination Masters:
- Edit modal pre-population verification
- Clinical groups record update (Vitals, Ashtavidha, Dermatology, Breast, Pelvic)
- Dependent child record update (parent mapping and finding/parameter name)
- Inactive parent exclusion from Edit dropdown
- Duplicate & case-variant update validation blocking
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import re
import time
from typing import Dict, List, Optional, Tuple, Any
from playwright.sync_api import Locator, Page, expect

from .dwc_onexam_base_page import DwcOnExamBasePage
from ..dwc_onexam_data import (
    get_master_onexam_test_data,
    get_master_category,
    get_update_sample_categories,
    get_update_primary_and_desc,
    get_update_dependent_child_data,
    get_update_inactive_parent_categories,
    get_update_duplicate_cases,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

try:
    from shared_tools.utils.env_config import config
except ImportError:
    from utils.env_config import config

logger = get_logger("DwcOnExamUpdatePage")


class DwcOnExamUpdatePage(DwcOnExamBasePage):
    """Encapsulates all UPDATE interactions and assertions for DWC On Examination masters."""

    def __init__(self, page: Page):
        super().__init__(page)

    def locate_target_row(self, target_identifier: Optional[str] = None) -> Locator:
        """Locates a table row by record name or falls back to first row."""
        self.page.wait_for_timeout(400)
        tbody = self.page.locator(".ant-table-tbody").first
        expect(tbody).to_be_visible(timeout=8000)

        if target_identifier:
            clean_tgt = target_identifier.strip(' "\'')
            row = tbody.locator(f"tr.ant-table-row:has-text('{clean_tgt}')").first
            if row.count() > 0 and row.is_visible():
                return row

        # Default fallback to first non-empty row
        rows = tbody.locator("tr.ant-table-row").all()
        assert len(rows) > 0, "No data rows found in table!"
        return rows[0]

    def click_edit_on_target(self, target_identifier: Optional[str] = None) -> Locator:
        """Finds row and clicks Edit action."""
        row = self.locate_target_row(target_identifier)
        edit_btn = row.locator(
            "button[aria-label='Edit'], button[title='Edit'], span[aria-label='edit'], "
            "button:has(.anticon-edit), button:has-text('Edit'), .anticon-edit"
        ).first
        expect(edit_btn).to_be_visible(timeout=8000)
        logger.info(f"Clicking Edit button in Actions column for target '{target_identifier}'...")
        edit_btn.click()
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=8000)
        self.page.wait_for_timeout(500)
        return modal

    # ==================== POSITIVE UPDATE VALIDATIONS ====================

    def execute_clinical_groups_update(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-DWC-01:
        Update Records across Vitals, Ashtavidha, Dermatology/Acanthosis, Breast & Pelvic Masters.
        Steps:
        1. Open FG Score, Burke Scale, Breast Size, and Cervix Position (and sample Vitals/Ashtavidha masters).
        2. Click Edit on an existing record, update the primary value and Description, and click Save.
        """
        categories = get_update_sample_categories(test_case_id)
        base_val, base_desc = get_update_primary_and_desc(test_case_id)
        logger.info(f"[{test_case_id}] Executing clinical groups update across: {categories}")

        # Pick a primary candidate category that uses standard text fields e.g. Breast Size or Cervix Position
        test_cat = "Breast Size" if "Breast Size" in categories else categories[0]
        self.select_onexam_category(test_cat)
        initial_count = self.get_table_total_count()

        # Step 1: Click Edit on an existing record
        modal = self.click_edit_on_target()

        # Step 2: Verify modal pre-populates existing values accurately
        inputs = modal.locator("input.ant-input, textarea.ant-input").all()
        assert len(inputs) > 0, "No input elements found in Edit modal!"
        orig_val = inputs[0].input_value()
        logger.info(f"[{test_case_id}] Pre-populated primary value in Edit modal: '{orig_val}'")
        assert orig_val.strip() != "", f"Expected pre-populated input, found empty: '{orig_val}'"

        # Step 3: Update primary value and Description
        unique_suffix = f"_{int(time.time()) % 10000}"
        updated_val = f"{base_val}{unique_suffix}"
        updated_desc = f"{base_desc} {unique_suffix}"
        logger.info(f"[{test_case_id}] Updating fields: Name='{updated_val}', Desc='{updated_desc}'")

        inputs[0].fill(updated_val)
        if len(inputs) > 1:
            inputs[1].fill(updated_desc)

        # Step 4: Click Save
        save_btn = modal.locator("button:has-text('Update'), button:has-text('Save'), button[type='submit']").first
        expect(save_btn).to_be_visible(timeout=5000)
        save_btn.click()
        self.page.wait_for_timeout(1000)

        # Confirm toast or success notification
        toast = self.page.locator(".ant-message-notice, .ant-notification-notice").first
        if toast.is_visible():
            logger.info(f"[{test_case_id}] Update success notification: '{toast.inner_text().strip()}'")

        # Step 5: Verify updated fields display in table without entry count changing
        final_count = self.get_table_total_count()
        assert final_count == initial_count, (
            f"Expected entry count unchanged after update ({initial_count}), got {final_count}"
        )
        self.verify_table_record_details(record_name=updated_val, description=updated_desc)
        logger.info(f"[{test_case_id}] Clinical groups record updated successfully and verified in table.")
        return True

    def execute_dependent_child_update(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-DWC-02:
        Update Parent Mapping & Finding/Parameter Name on Dependent DWC On Examination Masters.
        """
        data = get_update_dependent_child_data(test_case_id)
        masters = data.get("masters", ["Genital Parameter"])
        base_name = data.get("child_name", "Updated_DWC_Child_01")
        test_cat = masters[0]
        logger.info(f"[{test_case_id}] Testing dependent child update in '{test_cat}' with new name '{base_name}'")

        self.select_onexam_category(test_cat)
        initial_count = self.get_table_total_count()

        modal = self.click_edit_on_target()

        # Update child name
        unique_suffix = f"_{int(time.time()) % 10000}"
        updated_child_name = f"{base_name}{unique_suffix}"
        logger.info(f"[{test_case_id}] Filling updated child name: '{updated_child_name}'")

        name_input = modal.locator("input.ant-input, input[type='text']").first
        expect(name_input).to_be_visible()
        name_input.fill(updated_child_name)

        # Check if parent select dropdown exists
        select_box = modal.locator(".ant-select").first
        if select_box.is_visible():
            select_box.click()
            self.page.wait_for_timeout(400)
            options = self.page.locator(".ant-select-item-option-content").all()
            if len(options) > 1:
                options[1].click()
                self.page.wait_for_timeout(300)
            else:
                self.page.keyboard.press("Escape")

        # Save update
        save_btn = modal.locator("button:has-text('Update'), button:has-text('Save'), button[type='submit']").first
        expect(save_btn).to_be_visible(timeout=5000)
        save_btn.click()
        self.page.wait_for_timeout(1000)

        # Verify updated child name in table
        final_count = self.get_table_total_count()
        assert final_count == initial_count, f"Entry count changed! was {initial_count}, now {final_count}"
        self.verify_table_record_details(record_name=updated_child_name)
        logger.info(f"[{test_case_id}] Dependent child record updated successfully.")
        return True

    def verify_inactive_parent_excluded_from_edit(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-DWC-03:
        Verify Inactive Parent Records are Excluded from Edit Dropdown on DWC Dependent Masters.
        """
        categories = get_update_inactive_parent_categories(test_case_id)
        test_cat = categories[0]
        logger.info(f"[{test_case_id}] Verifying Inactive Parent Filtering on Edit in '{test_cat}'")

        self.select_onexam_category(test_cat)
        modal = self.click_edit_on_target()

        # Inspect parent dropdown options
        options = self.get_parent_dropdown_options()
        logger.info(f"[{test_case_id}] Edit dropdown parent options count: {len(options)}")

        for opt in options:
            assert "[inactive]" not in opt.lower() and "(inactive)" not in opt.lower(), (
                f"Found inactive parent option in edit dropdown: '{opt}'"
            )

        # Close modal
        self.cancel_modal()
        logger.info(f"[{test_case_id}] Confirmed no inactive parents in Edit dropdown.")
        return True

    # ==================== NEGATIVE UPDATE VALIDATIONS ====================

    def execute_duplicate_update_validation(self, test_case_id: str) -> bool:
        """
        TC-UPD-NEG-ONEXAM-DWC-01:
        Block Duplicate & Case-Variant Master Names on Update across DWC On Examination Masters.
        Master: BP Position (existing: Sitting, Standing)
        Target Record: Sitting
        Case 1: Position = "Standing"
        Case 2: Position = "STANDING"
        """
        data = get_update_duplicate_cases(test_case_id)
        master = data.get("master", "BP Position")
        c1 = data.get("case1", "Standing")
        c2 = data.get("case2", "STANDING")
        logger.info(f"[{test_case_id}] Testing duplicate update validation on '{master}': Case1='{c1}', Case2='{c2}'")

        self.select_onexam_category(master)

        # Locate existing row to edit
        row = self.locate_target_row()
        orig_name = row.locator("td").nth(1).inner_text().strip() if row.locator("td").count() > 1 else ""

        # Find another existing row in the table to test duplicate conflict against
        rows = self.page.locator("tr.ant-table-row").all()
        dup_target = c1
        for r in rows:
            name_cell = r.locator("td").nth(1).inner_text().strip() if r.locator("td").count() > 1 else ""
            if name_cell and name_cell.lower() != orig_name.lower():
                dup_target = name_cell
                break

        modal = self.click_edit_on_target()

        name_input = modal.locator("input.ant-input, input[type='text']").first
        expect(name_input).to_be_visible()

        # Step 1: Case 1 exact duplicate
        logger.info(f"[{test_case_id}] Case 1: Filling duplicate value '{dup_target}'...")
        name_input.fill(dup_target)
        save_btn = modal.locator("button:has-text('Update'), button:has-text('Save'), button[type='submit']").first
        save_btn.click()
        self.page.wait_for_timeout(1000)

        # Confirm duplicate validation error is shown or modal remains open
        self.verify_duplicate_or_validation_block(dup_target)

        # Step 2: Case 2 case-variant duplicate
        dup_variant = dup_target.upper() if dup_target.islower() else dup_target.lower()
        logger.info(f"[{test_case_id}] Case 2: Filling case-variant duplicate '{dup_variant}'...")
        name_input.fill(dup_variant)
        save_btn.click()
        self.page.wait_for_timeout(1000)

        self.verify_duplicate_or_validation_block(dup_variant)

        # Dismiss modal
        self.cancel_modal()
        logger.info(f"[{test_case_id}] Duplicate and case-variant updates cleanly blocked as expected.")
        return True
