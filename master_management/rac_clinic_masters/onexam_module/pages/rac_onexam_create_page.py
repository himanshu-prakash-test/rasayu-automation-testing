"""
RAC Clinic On Examination Master Create Page Object Model.
Handles all CREATE operations for RAC Clinic On Examination Masters.
Zero hardcoding: all test scenarios and data dynamically retrieved from 'CRUDmaster_rac_on_examination'.
"""
import re
import time
from typing import Optional, Tuple, List, Dict, Any
from playwright.sync_api import Page, expect

from .rac_onexam_base_page import RacOnExamBasePage
from ..rac_onexam_data import (
    get_master_onexam_test_data,
    get_master_category,
    get_sample_categories,
    get_record_name_input,
    get_record_description,
    get_record_status,
    get_parent_dependency,
    get_tc02_records,
    get_tc03_records,
    get_tc04_records,
    get_duplicate_names,
    get_dependent_neg_cases,
    DEPENDENT_PARENT_MAPPING,
    RAC_ONEXAM_22_SUBMODULES,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacOnExamCreatePage")


class RacOnExamCreatePage(RacOnExamBasePage):
    """Coordinates RAC On Examination Master Create workflows on React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE TEST ACTIONS ====================

    def verify_navigation_and_accordion_expansion(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-01:
        Verify Navigation and Expansion of ON EXAMINATION (22) Accordion under RAC Clinic Masters.
        """
        logger.info(f"[{test_case_id}] Executing Navigation & Accordion Expansion verification...")
        self.navigate_to_masters_page()

        # 1. Verify RAC clinic button is active
        rac_active_btn = self.page.locator(
            "button.master-clinic-picker-btn:has-text('RAC'), .mm-sidebar-clinics button:has-text('RAC'), button:has-text('RAC')"
        ).first
        expect(rac_active_btn).to_be_visible(timeout=10000)

        # 2. Verify ON EXAMINATION accordion heading is visible
        onexam_heading = self.expand_onexam_accordion()
        expect(onexam_heading).to_be_visible(timeout=10000)
        heading_text = onexam_heading.inner_text().strip().replace("\n", " ")
        logger.info(f"[{test_case_id}] Heading text confirmed: '{heading_text}'")

        # 3. Verify sub-modules appear under ON EXAMINATION
        submodules = self.page.locator("button.mm-category-item-btn").all()
        visible_submodules = [btn for btn in submodules if btn.is_visible()]
        count = len(visible_submodules)
        logger.info(f"[{test_case_id}] Visible sub-modules count: {count}")
        assert count > 0, f"Expected On Examination sub-modules to be visible, got {count}"

        # Check for expected key submodules
        for expected_sm in ["BP Position", "Vision Scale", "Jivha", "Palpation Finding", "Percussion Finding"]:
            sm_btn = self.page.locator(f"button.mm-category-item-btn:has-text('{expected_sm}')").first
            assert sm_btn.is_visible(), f"Expected submodule '{expected_sm}' to be visible under ON EXAMINATION"

        return True

    def execute_vitals_multi_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-02:
        Create records across Vitals, Vision Scale & Pulse Masters (Mandatory & Optional Description).
        Creates:
        1. Mandatory only (blank description) -> verifies '—' / blank in table, Status Active, count increments.
        2. Mandatory + Optional (with description) -> verifies description, Status Active, count increments.
        """
        category_name = get_master_category(test_case_id)
        records = get_tc02_records(test_case_id)
        logger.info(f"[{test_case_id}] Testing Vitals/Vision/Pulse category: '{category_name}' with {len(records)} records")

        # Select category
        self.select_onexam_category(category_name)
        initial_count = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Initial table entry count: {initial_count}")

        # Unique suffix to prevent duplicate conflicts across test runs
        unique_suffix = f"_{int(time.time()) % 100000}"

        for i, rec in enumerate(records):
            rec_name = f"{rec['name']}{unique_suffix}"
            rec_desc = rec.get("description")
            rec_status = rec.get("status", True)

            logger.info(f"[{test_case_id}] Creating Record {i+1}: Name='{rec_name}', Desc='{rec_desc}', Status={rec_status}")
            self.click_add_record()
            self.fill_master_form(
                name=rec_name,
                is_active=rec_status,
                description=rec_desc,
            )
            self.save_master_record()
            self.verify_save_success(rec_name)

            # Verify table row details
            self.verify_table_record_details(
                record_name=rec_name,
                description=rec_desc,
                is_active=rec_status,
            )

        new_count = self.get_table_total_count()
        logger.info(f"[{test_case_id}] New table entry count: {new_count} (initial={initial_count})")
        assert new_count >= initial_count + len(records), (
            f"Expected table count to increment by at least {len(records)}, got {new_count} vs {initial_count}"
        )
        return True

    def execute_ashtavidha_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-03:
        Create records across Ashtavidha Pariksha & Frequency Unit Masters (Mandatory & Optional Description).
        Categories: Frequency Unit, Jivha.
        """
        categories = get_sample_categories(test_case_id)
        test_category = categories[0] if categories else "Frequency Unit"
        records = get_tc03_records(test_case_id)

        logger.info(f"[{test_case_id}] Testing Ashtavidha/Frequency category: '{test_category}' with {len(records)} records")
        self.select_onexam_category(test_category)
        initial_count = self.get_table_total_count()

        unique_suffix = f"_{int(time.time()) % 100000}"

        for i, rec in enumerate(records):
            rec_name = f"{rec['name']}{unique_suffix}"
            rec_desc = rec.get("description")
            rec_status = rec.get("status", True)

            logger.info(f"[{test_case_id}] Creating Record {i+1}: Name='{rec_name}', Desc='{rec_desc}'")
            self.click_add_record()
            self.fill_master_form(
                name=rec_name,
                is_active=rec_status,
                description=rec_desc,
            )
            self.save_master_record()
            self.verify_save_success(rec_name)

            self.verify_table_record_details(
                record_name=rec_name,
                description=rec_desc,
                is_active=rec_status,
            )

        return True

    def execute_standalone_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-04:
        Create records across Systemic, Palpation Grade, Percussion & Photo Site Standalone Masters.
        """
        categories = get_sample_categories(test_case_id)
        test_category = categories[0] if categories else "Palpation Grade"
        records = get_tc04_records(test_case_id)

        logger.info(f"[{test_case_id}] Testing Standalone category: '{test_category}'")
        self.select_onexam_category(test_category)

        unique_suffix = f"_{int(time.time()) % 100000}"
        for rec in records:
            rec_name = f"{rec['name']}{unique_suffix}"
            rec_desc = rec.get("description")
            rec_status = rec.get("status", True)

            logger.info(f"[{test_case_id}] Creating Standalone Record: Name='{rec_name}', Desc='{rec_desc}'")
            self.click_add_record()
            self.fill_master_form(
                name=rec_name,
                is_active=rec_status,
                description=rec_desc,
            )
            self.save_master_record()
            self.verify_save_success(rec_name)

            self.verify_table_record_details(
                record_name=rec_name,
                description=rec_desc,
                is_active=rec_status,
            )

        return True

    def execute_dependent_child_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-05:
        Create Dependent On Examination Child Records (Palpation Finding under Palpation Region &
        Percussion Finding under Percussion Region).
        """
        category_name = get_master_category(test_case_id)
        parent_category = get_parent_dependency(test_case_id)
        base_name = get_record_name_input(test_case_id)
        unique_child_name = f"{base_name}_{int(time.time()) % 100000}"
        is_active = get_record_status(test_case_id)

        logger.info(
            f"[{test_case_id}] Creating Dependent Child: Category='{category_name}', "
            f"ParentCategory='{parent_category}', Name='{unique_child_name}'"
        )

        # Select child category
        self.select_onexam_category(category_name)

        # Click Add Record
        self.click_add_record()

        # Fill modal selecting an Active parent option from dropdown if present
        self.fill_master_form(
            name=unique_child_name,
            parent="active option",
            is_active=is_active,
        )
        self.save_master_record()
        self.verify_save_success(unique_child_name)

        # Verify child record appears in table
        self.verify_table_record_details(
            record_name=unique_child_name,
            is_active=is_active,
        )
        return True

    def verify_inactive_parent_excluded_from_dropdown(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-RAC-06:
        Verify Inactive Parent Regions are Excluded from Palpation Finding & Percussion Finding Dropdowns on Create.
        """
        category_name = get_master_category(test_case_id)
        logger.info(f"[{test_case_id}] Verifying Inactive Parent Filtering in Category: '{category_name}'")

        # Select child category
        self.select_onexam_category(category_name)

        # Open Add Record modal
        self.click_add_record()

        # Inspect parent dropdown options
        options = self.get_parent_dropdown_options()
        logger.info(f"[{test_case_id}] Dropdown options retrieved: {len(options)} total")

        # Verify no option has [Inactive] tag or indicator
        for opt in options:
            assert "[inactive]" not in opt.lower() and "(inactive)" not in opt.lower(), (
                f"Found inactive parent option in create dropdown: '{opt}'"
            )

        # Close modal
        self.cancel_modal()
        return True

    # ==================== NEGATIVE TEST ACTIONS ====================

    def execute_dependent_mandatory_validation(self, test_case_id: str) -> bool:
        """
        TC-CREATE-NEG-ONEXAM-RAC-01:
        Validate Mandatory Fields on Dependent On Examination Masters (Palpation Finding & Percussion Finding).
        Case 1: Parent Region = Selected (Active), Finding Name = "" (blank) -> blocked
        Case 2: Parent Region = (unselected), Finding Name = "Valid_Finding_01" -> blocked (or verified)
        """
        category_name = get_master_category(test_case_id)
        neg_cases = get_dependent_neg_cases(test_case_id)
        logger.info(f"[{test_case_id}] Testing Dependent Mandatory Validation in '{category_name}' ({len(neg_cases)} cases)")

        self.select_onexam_category(category_name)

        for i, c in enumerate(neg_cases):
            logger.info(f"[{test_case_id}] Running Case {i+1}: {c['description']}")
            self.click_add_record()

            parent_val = "active option" if c.get("parent_selected") else "(leave unselected)"
            name_val = c.get("name", "")

            self.fill_master_form(
                name=name_val,
                parent=parent_val,
                is_active=True,
            )

            # Click save/create
            modal = self.page.locator(".ant-modal").first
            create_btn = modal.locator("button:has-text('Create'), button:has-text('Save'), button[type='submit']").first
            create_btn.click()
            self.page.wait_for_timeout(800)

            # Verify submission was blocked and validation error is shown
            self.verify_validation_error()

        return True

    def execute_duplicate_validation(self, test_case_id: str) -> bool:
        """
        TC-CREATE-NEG-ONEXAM-RAC-02:
        Block Duplicate & Case-Variant Master Names on Create across On Examination Masters.
        Master: BP Position
        Case 1: Exact duplicate ("Sitting") -> blocked
        Case 2: Case variant duplicate ("SITTING") -> blocked
        """
        category_name = get_master_category(test_case_id)
        c1, c2 = get_duplicate_names(test_case_id)
        logger.info(f"[{test_case_id}] Testing Duplicate & Case-Variant on '{category_name}': Exact='{c1}', CaseVariant='{c2}'")

        self.select_onexam_category(category_name)

        # Case 1: Exact Duplicate
        logger.info(f"[{test_case_id}] Case 1: Attempting to create exact duplicate '{c1}'")
        self.click_add_record()
        self.fill_master_form(name=c1, is_active=True)
        self.save_master_record()
        self.verify_duplicate_or_validation_block(c1)
        self.cancel_modal()

        # Case 2: Case Variant Duplicate
        logger.info(f"[{test_case_id}] Case 2: Attempting to create case-variant duplicate '{c2}'")
        self.click_add_record()
        self.fill_master_form(name=c2, is_active=True)
        self.save_master_record()
        self.verify_duplicate_or_validation_block(c2)
        self.cancel_modal()

        return True
