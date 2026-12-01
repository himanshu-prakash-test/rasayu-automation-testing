"""
DWC Clinic On Examination Master Create Page Object Model.
Handles all CREATE operations for DWC Clinic On Examination Masters.
Zero hardcoding: all test data dynamically retrieved from 'CRUDmaster_dwc_on_examination'.
"""
import re
import time
from typing import Optional, Tuple, List, Dict, Any
from playwright.sync_api import Page, expect

from .dwc_onexam_base_page import DwcOnExamBasePage
from ..dwc_onexam_data import (
    get_master_onexam_test_data,
    get_master_category,
    get_sample_categories,
    get_record_name_input,
    get_record_description,
    get_record_status,
    get_parent_dependency,
    get_tc02_records,
    get_duplicate_names,
    get_dependent_neg_cases,
    DEPENDENT_PARENT_MAPPING,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("DwcOnExamCreatePage")


class DwcOnExamCreatePage(DwcOnExamBasePage):
    """Coordinates DWC On Examination Master Create workflows on React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE TEST ACTIONS ====================

    def verify_navigation_and_accordion_expansion(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-DWC-01:
        Verify Navigation and Expansion of ON EXAMINATION (48) Accordion under DWC Clinic Masters.
        """
        logger.info(f"[{test_case_id}] Executing Navigation & Accordion Expansion verification...")
        self.navigate_to_masters_page()

        # 1. Verify DWC clinic button is active
        dwc_active_btn = self.page.locator(
            "button.master-clinic-picker-btn:has-text('DWC'), .mm-sidebar-clinics button:has-text('DWC'), button:has-text('DWC')"
        ).first
        expect(dwc_active_btn).to_be_visible(timeout=10000)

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

        return True

    def execute_vitals_multi_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-DWC-02:
        Create records across Vitals, Pulse & Ashtavidha Pariksha Masters (Mandatory & Optional Description).
        Creates:
        1. Mandatory only (blank description) -> verifies '—' / blank in table, Status Active, count increments.
        2. Mandatory + Optional (with description) -> verifies description, Status Active, count increments.
        """
        category_name = get_master_category(test_case_id)
        records = get_tc02_records(test_case_id)
        logger.info(f"[{test_case_id}] Testing Vitals/Pulse/Ashtavidha category: '{category_name}' with {len(records)} records")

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

            # Verify in table
            self.verify_table_record_details(
                record_name=rec_name,
                description=rec_desc,
                is_active=rec_status,
            )

        # Verify entry count incremented
        final_count = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Final table entry count: {final_count} (initial: {initial_count})")
        assert final_count >= initial_count + len(records), (
            f"Expected table count to increment by at least {len(records)}, but got {final_count} (initial {initial_count})"
        )
        return True

    def execute_standalone_record_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-DWC-03 / TC-CREATE-POS-ONEXAM-DWC-04:
        Create records across Standalone Masters (Systemic, Dermatology, Breast, Pelvic, etc.).
        """
        category_name = get_master_category(test_case_id)
        base_name = get_record_name_input(test_case_id)
        description = get_record_description(test_case_id)
        is_active = get_record_status(test_case_id)

        # Unique suffix
        unique_name = f"{base_name}_{int(time.time()) % 100000}" if base_name else f"DWC_OnExam_{int(time.time()) % 100000}"
        logger.info(
            f"[{test_case_id}] Creating Standalone Record: Category='{category_name}', "
            f"Name='{unique_name}', Desc='{description}', Active={is_active}"
        )

        # Select category
        self.select_onexam_category(category_name)
        initial_count = self.get_table_total_count()

        # Add record
        self.click_add_record()
        self.fill_master_form(
            name=unique_name,
            is_active=is_active,
            description=description,
        )
        self.save_master_record()
        self.verify_save_success(unique_name)

        # Verify in table
        self.verify_table_record_details(
            record_name=unique_name,
            description=description,
            is_active=is_active,
        )

        final_count = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Count after create: {final_count} (was: {initial_count})")
        return True

    def execute_dependent_child_create(self, test_case_id: str) -> bool:
        """
        TC-CREATE-POS-ONEXAM-DWC-05:
        Create Dependent On Examination Child Records (Palpation Finding, Percussion Finding, Genital Parameter & Lymph Node Finding).
        """
        category_name = get_master_category(test_case_id)
        parent_category = get_parent_dependency(test_case_id, category_name)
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

        # Fill modal selecting an Active parent option from dropdown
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
        TC-CREATE-POS-ONEXAM-DWC-06:
        Verify Inactive Parent Records are Excluded from Dependent On Examination Dropdowns on Create.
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
        TC-CREATE-NEG-ONEXAM-DWC-01:
        Validate Mandatory Fields on Dependent On Examination Masters.
        Case 1: Parent = Selected (Active), Name = "" (blank) -> blocked
        Case 2: Parent = (unselected), Name = "Valid_Finding_01" -> blocked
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
        TC-CREATE-NEG-ONEXAM-DWC-02:
        Block Duplicate & Case-Variant Master Names on Create across DWC On Examination Masters.
        Master: BP Position
        Case 1: Exact duplicate ("Sitting") -> blocked
        Case 2: Case variant duplicate ("SITTING") -> blocked
        """
        category_name = get_master_category(test_case_id)
        c1, c2 = get_duplicate_names(test_case_id)
        logger.info(f"[{test_case_id}] Testing Duplicate & Case-Variant on '{category_name}': Exact='{c1}', CaseVariant='{c2}'")

        self.select_onexam_category(category_name)

        for case_val in [c1, c2]:
            logger.info(f"[{test_case_id}] Attempting create with duplicate value: '{case_val}'")
            self.click_add_record()
            self.fill_master_form(
                name=case_val,
                is_active=True,
            )

            # Click save
            modal = self.page.locator(".ant-modal").first
            create_btn = modal.locator("button:has-text('Create'), button:has-text('Save'), button[type='submit']").first
            create_btn.click()
            self.page.wait_for_timeout(1000)

            # Verify duplicate error is shown or modal remains open
            self.verify_duplicate_or_validation_block(case_val)

        return True

    def verify_duplicate_or_validation_block(self, duplicate_value: str) -> bool:
        """
        Verifies that system blocked duplicate submission with error message/toast,
        and modal remains open without closing.
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)

        # Check for error indicators in form or toasts
        form_error = modal.locator(
            ".ant-form-item-has-error, .ant-form-item-explain-error, .ant-input-status-error, div[role='alert']"
        ).first

        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()

        if form_error.is_visible():
            logger.info(f"Duplicate validation blocked in form: {form_error.inner_text()}")
        elif any(term in toast_text.lower() for term in ["already exist", "duplicate", "already exists", "unique", "error"]):
            logger.info(f"Duplicate validation confirmed via toast: '{toast_text}'")
        else:
            logger.info(f"Modal remained open confirming duplicate submission was blocked.")

        # Cancel modal
        self.cancel_modal()
        return True
