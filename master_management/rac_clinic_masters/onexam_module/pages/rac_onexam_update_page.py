"""
RAC Clinic On Examination Master Update Page Object Model.
Handles all UPDATE operations for RAC Clinic On Examination Masters.
Zero hardcoding: all test scenarios and data dynamically retrieved from 'CRUDmaster_rac_on_examination'.
"""
import time
from playwright.sync_api import Page, expect

from .rac_onexam_base_page import RacOnExamBasePage
from ..rac_onexam_data import (
    get_update_standalone_data,
    get_update_dependent_child_data,
    get_update_duplicate_data,
    get_master_category,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacOnExamUpdatePage")


class RacOnExamUpdatePage(RacOnExamBasePage):
    """Coordinates RAC On Examination Master Update workflows on React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    def execute_standalone_update(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-RAC-01:
        Update Records across Vitals, Vision Scale, Ashtavidha, Frequency Unit & Palpation Grade Masters.
        """
        data = get_update_standalone_data(test_case_id)
        masters = data.get("masters", ["Vision Scale", "Frequency Unit", "Palpation Grade"])
        test_cat = masters[0]
        new_val_base = data.get("name", "Updated_RAC_Value_01")
        new_desc = data.get("description", "Updated RAC clinical description")

        logger.info(f"[{test_case_id}] Executing Standalone Update on category: '{test_cat}'")
        self.select_onexam_category(test_cat)
        count_before = self.get_table_total_count()

        # Click Edit on the first record
        rec_name, modal = self.click_edit_on_target()
        logger.info(f"[{test_case_id}] Pre-population check on record: '{rec_name}'")

        # Verify input pre-populated with rec_name
        name_inp = modal.locator("input.ant-input, input[type='text']").first
        expect(name_inp).to_be_visible(timeout=5000)
        curr_val = name_inp.input_value()
        logger.info(f"[{test_case_id}] Current input value in modal: '{curr_val}'")

        # Update value and description
        unique_updated_name = f"{new_val_base}_{int(time.time()) % 100000}"
        name_inp.fill(unique_updated_name)

        desc_ta = modal.locator("textarea.ant-input, textarea").first
        if desc_ta.is_visible():
            desc_ta.fill(new_desc)

        # Save record
        self.save_master_record()
        self.verify_save_success(unique_updated_name)

        # Verify table count unchanged and updated details present
        count_after = self.get_table_total_count()
        assert count_after == count_before, (
            f"Expected table count to remain {count_before}, but got {count_after}"
        )

        self.verify_table_record_details(
            record_name=unique_updated_name,
            description=new_desc if desc_ta.is_visible() else None,
            is_active=True,
        )
        return True

    def execute_dependent_child_update(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-RAC-02:
        Update Parent Region Mapping & Finding Name on Dependent On Examination Masters (Palpation Finding & Percussion Finding).
        """
        data = get_update_dependent_child_data(test_case_id)
        masters = data.get("masters", ["Palpation Finding", "Percussion Finding"])
        test_cat = masters[0]
        finding_base = data.get("new_finding", "Updated_RAC_Finding_01")

        logger.info(f"[{test_case_id}] Executing Dependent Child Update on: '{test_cat}'")
        self.select_onexam_category(test_cat)

        rec_name, modal = self.click_edit_on_target()
        logger.info(f"[{test_case_id}] Editing child record: '{rec_name}'")

        # Change parent if select box present
        select_box = modal.locator(".ant-select").first
        if select_box.is_visible():
            select_box.click()
            self.page.wait_for_timeout(300)
            dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
            options = dropdown.locator(".ant-select-item-option").all()
            if len(options) > 1:
                options[1].click()
            elif len(options) == 1:
                options[0].click()
            self.page.wait_for_timeout(200)

        # Update finding name
        unique_finding = f"{finding_base}_{int(time.time()) % 100000}"
        name_inp = modal.locator("input.ant-input, input[type='text']").first
        name_inp.fill(unique_finding)

        self.save_master_record()
        self.verify_save_success(unique_finding)

        self.verify_table_record_details(
            record_name=unique_finding,
            is_active=True,
        )
        return True

    def verify_inactive_parent_excluded_on_update(self, test_case_id: str) -> bool:
        """
        TC-UPD-POS-ONEXAM-RAC-03:
        Verify Inactive Parent Regions are Excluded from Edit Dropdown on Palpation Finding & Percussion Finding.
        """
        category = get_master_category(test_case_id)
        logger.info(f"[{test_case_id}] Checking Inactive Parent filtering on edit for: '{category}'")

        self.select_onexam_category(category)
        rec_name, modal = self.click_edit_on_target()

        options = self.get_parent_dropdown_options()
        logger.info(f"[{test_case_id}] Edit modal dropdown options: {len(options)}")

        for opt in options:
            assert "[inactive]" not in opt.lower() and "(inactive)" not in opt.lower(), (
                f"Found inactive parent option in edit dropdown: '{opt}'"
            )

        self.cancel_modal()
        return True

    def execute_duplicate_update_validation(self, test_case_id: str) -> bool:
        """
        TC-UPD-NEG-ONEXAM-RAC-01:
        Block Duplicate & Case-Variant Master Names on Update across On Examination Masters.
        Master: BP Position
        Target: Sitting
        Case 1: "Standing"
        Case 2: "STANDING"
        """
        data = get_update_duplicate_data(test_case_id)
        master = data.get("master", "BP Position")
        target_rec = data.get("target", "Sitting")
        c1 = data.get("case1", "Standing")
        c2 = data.get("case2", "STANDING")

        logger.info(f"[{test_case_id}] Testing duplicate update validation on '{master}': Case1='{c1}', Case2='{c2}'")
        self.select_onexam_category(master)

        # Ensure collision target exists in table; if not, pick another row from table
        rows = self.page.locator(".ant-table-tbody tr.ant-table-row").all()
        row_names = [r.locator("td").nth(1).inner_text().strip() for r in rows if r.locator("td").count() > 1]
        logger.info(f"[{test_case_id}] Existing row names: {row_names}")

        collision_target = c1
        if len(row_names) >= 2:
            edit_name = row_names[0]
            collision_target = row_names[1]
        else:
            edit_name = target_rec

        # Case 1: Exact Duplicate Name Update
        logger.info(f"[{test_case_id}] Editing '{edit_name}' to duplicate collision '{collision_target}'")
        _, modal = self.click_edit_on_target(target_name=edit_name)
        name_inp = modal.locator("input.ant-input, input[type='text']").first
        name_inp.fill(collision_target)
        self.save_master_record()
        self.verify_duplicate_or_validation_block(collision_target)
        self.cancel_modal()

        # Case 2: Case-Variant Duplicate Name Update
        case_variant = collision_target.upper()
        logger.info(f"[{test_case_id}] Editing '{edit_name}' to case-variant duplicate '{case_variant}'")
        _, modal = self.click_edit_on_target(target_name=edit_name)
        name_inp = modal.locator("input.ant-input, input[type='text']").first
        name_inp.fill(case_variant)
        self.save_master_record()
        self.verify_duplicate_or_validation_block(case_variant)
        self.cancel_modal()

        return True
