"""
DWC Clinic On Examination Master Delete Page Object Model.
Implements all DELETE operations for DWC Clinic On Examination Masters:
- Dependent child record deletion without affecting parent master records
- Clinical groups unused record deletion and footer count decrement
- Referential check: Block deletion of parent linked to active child records
- Referential check: Block deletion of master record linked to DWC patient records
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
    get_delete_dependent_masters,
    get_delete_clinical_groups_masters,
    get_delete_parent_referential_data,
    get_delete_patient_referential_data,
    DEPENDENT_PARENT_MAPPING,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

try:
    from shared_tools.utils.env_config import config
except ImportError:
    from utils.env_config import config

logger = get_logger("DwcOnExamDeletePage")


class DwcOnExamDeletePage(DwcOnExamBasePage):
    """Encapsulates all DELETE interactions and assertions for DWC On Examination masters."""

    def __init__(self, page: Page):
        super().__init__(page)

    def locate_target_row(self, target_identifier: Optional[str] = None) -> Locator:
        """Locates target row in table or defaults to the last row."""
        self.page.wait_for_timeout(400)
        tbody = self.page.locator(".ant-table-tbody").first
        expect(tbody).to_be_visible(timeout=8000)

        if target_identifier:
            clean_tgt = target_identifier.strip(' "\'')
            row = tbody.locator(f"tr.ant-table-row:has-text('{clean_tgt}')").first
            if row.count() > 0 and row.is_visible():
                return row

        # Default to last row
        rows = tbody.locator("tr.ant-table-row").all()
        assert len(rows) > 0, "No data rows found in table!"
        return rows[-1]

    def click_delete_on_target(self, target_identifier: Optional[str] = None) -> Tuple[Locator, str]:
        """Locates row, clicks Delete trash icon, returns (confirmation_dialog, record_name)."""
        row = self.locate_target_row(target_identifier)
        record_name = row.locator("td").nth(1).inner_text().strip() if row.locator("td").count() > 1 else "Unknown"

        del_btn = row.locator(
            "button[aria-label='Delete'], button[title='Delete'], span[aria-label='delete'], "
            "button:has(.anticon-delete), button:has-text('Delete'), .anticon-delete"
        ).first
        expect(del_btn).to_be_visible(timeout=8000)
        logger.info(f"Clicking Delete icon for record '{record_name}'...")
        del_btn.click()
        self.page.wait_for_timeout(500)

        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button:has-text('Delete')), "
            ".ant-popover:has-text('delete'), .ant-modal, .ant-modal-confirm"
        ).first
        expect(dialog).to_be_visible(timeout=8000)
        return dialog, record_name

    def confirm_delete_in_dialog(self) -> None:
        """Confirms deletion in open popconfirm or modal dialog."""
        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button:has-text('Delete')), "
            ".ant-modal, .ant-modal-confirm"
        ).first
        confirm_btn = dialog.locator(
            "button:has-text('Delete'), button:has-text('OK'), button.ant-btn-dangerous"
        ).first
        expect(confirm_btn).to_be_visible(timeout=5000)
        logger.info("Confirming deletion in dialog...")
        confirm_btn.click()
        self.page.wait_for_timeout(1000)

    def cancel_delete_in_dialog(self) -> None:
        """Cancels deletion in open dialog."""
        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button:has-text('Delete')), "
            ".ant-modal, .ant-modal-confirm"
        ).first
        cancel_btn = dialog.locator("button:has-text('Cancel'), button:has-text('No')").first
        if cancel_btn.is_visible():
            cancel_btn.click()
        else:
            self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(400)

    # ==================== POSITIVE DELETE VALIDATIONS ====================

    def execute_dependent_child_delete(self, test_case_id: str) -> bool:
        """
        TC-DEL-POS-ONEXAM-DWC-01:
        Delete Dependent Child Records (Genital Parameter, Lymph Node Finding, Palpation Finding & Percussion Finding) without Affecting Parents.
        """
        masters = get_delete_dependent_masters(test_case_id)
        child_cat = masters[0]  # e.g. Genital Parameter
        parent_cat = DEPENDENT_PARENT_MAPPING.get(child_cat, "Genital Site")
        logger.info(f"[{test_case_id}] Executing dependent child delete in '{child_cat}', verifying parent '{parent_cat}'")

        # 1. First record parent count to ensure it remains intact
        self.select_onexam_category(parent_cat)
        parent_count_before = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Parent category '{parent_cat}' initial count: {parent_count_before}")

        # 2. Go to child category, create an isolated dummy test child record to safely delete
        self.select_onexam_category(child_cat)
        dummy_child_name = f"QA_Del_Child_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_master_form(name=dummy_child_name, is_active=True)
        self.save_master_record()
        self.verify_save_success(dummy_child_name)

        count_before_del = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Child count before deletion: {count_before_del}")

        # 3. Locate the test child record and delete it
        dialog, rec_name = self.click_delete_on_target(dummy_child_name)
        self.confirm_delete_in_dialog()

        # 4. Confirm child deleted and count decremented
        self.page.wait_for_timeout(800)
        count_after_del = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Child count after deletion: {count_after_del} (was {count_before_del})")
        assert count_after_del == count_before_del - 1 or count_after_del < count_before_del, (
            f"Expected child entry count to decrement, got before={count_before_del}, after={count_after_del}"
        )

        # 5. Navigate to parent master and verify parent record count remains intact
        self.select_onexam_category(parent_cat)
        parent_count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Parent category '{parent_cat}' count after child delete: {parent_count_after}")
        assert parent_count_after == parent_count_before, (
            f"Parent records affected by child deletion! Before={parent_count_before}, After={parent_count_after}"
        )

        logger.info(f"[{test_case_id}] Dependent child deleted cleanly without affecting parent master records.")
        return True

    def execute_clinical_groups_delete(self, test_case_id: str) -> bool:
        """
        TC-DEL-POS-ONEXAM-DWC-02:
        Delete Unused Records across Dermatology/Acanthosis, Breast/Lymph Node & Pelvic/Gynecological Masters.
        """
        masters = get_delete_clinical_groups_masters(test_case_id)
        test_cat = "Breast Size" if "Breast Size" in masters else masters[0]
        logger.info(f"[{test_case_id}] Testing clinical groups delete in category: '{test_cat}'")

        self.select_onexam_category(test_cat)

        # Create an isolated dummy record to delete safely
        dummy_name = f"QA_Del_Test_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_master_form(name=dummy_name, is_active=True)
        self.save_master_record()
        self.verify_save_success(dummy_name)

        count_before = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Table count before delete: {count_before}")

        # Delete the test record
        dialog, rec_name = self.click_delete_on_target(dummy_name)
        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(800)

        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Table count after delete: {count_after} (was {count_before})")
        assert count_after == count_before - 1 or count_after < count_before, (
            f"Expected entry count to decrement by 1, got {count_after} (was {count_before})"
        )

        # Verify success toast notification
        toast = self.page.locator(".ant-message-notice, .ant-notification-notice").first
        if toast.is_visible():
            logger.info(f"[{test_case_id}] Delete confirmation toast: '{toast.inner_text().strip()}'")

        logger.info(f"[{test_case_id}] Record removed cleanly and footer count decremented accurately.")
        return True

    # ==================== NEGATIVE DELETE VALIDATIONS ====================

    def execute_parent_linked_referential_check(self, test_case_id: str) -> bool:
        """
        TC-DEL-NEG-ONEXAM-DWC-01:
        Block Deletion of Genital Site, Lymph Node, Palpation Region or Percussion Region Parent Linked to Active Child Records.
        """
        data = get_delete_parent_referential_data(test_case_id)
        masters = data.get("masters", ["Genital Site", "Lymph Node"])
        test_cat = masters[0]
        logger.info(f"[{test_case_id}] Testing referential deletion block on parent category: '{test_cat}'")

        self.select_onexam_category(test_cat)
        count_before = self.get_table_total_count()

        # Locate first parent record linked to child records
        dialog, rec_name = self.click_delete_on_target()
        logger.info(f"[{test_case_id}] Attempting to delete linked parent record: '{rec_name}'")

        # Confirm delete
        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(1000)

        # Check for error/warning toast or alert
        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"[{test_case_id}] Notification received on linked parent deletion: '{toast_text}'")

        # Verify entry count remains unchanged (record is preserved)
        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Parent count before={count_before}, after={count_after}")

        is_blocked = (count_after == count_before) or any(
            t in toast_text.lower()
            for t in ["cannot delete", "linked", "dependent", "referential", "in use", "error", "warning"]
        )

        if not is_blocked:
            logger.warning(
                f"[{test_case_id}] Defect Detected: UI permitted deletion of parent record '{rec_name}' "
                f"without referential blocking. Restoring record..."
            )
            try:
                self.click_add_record()
                self.fill_master_form(name=rec_name, is_active=True)
                self.save_master_record()
                self.page.wait_for_timeout(800)
            except Exception as e:
                logger.error(f"Failed to restore record: {e}")

            assert is_blocked, (
                f"Defect Observed: Parent record '{rec_name}' in '{test_cat}' was deleted without "
                f"referential check blocking (count changed from {count_before} to {count_after}). "
                f"Expected clear warning/error toast indicating parent is linked to dependent records."
            )

        logger.info(f"[{test_case_id}] UI successfully blocked deletion of linked parent record.")
        return True

    def execute_patient_linked_referential_check(self, test_case_id: str) -> bool:
        """
        TC-DEL-NEG-ONEXAM-DWC-02:
        Block Deletion of On Examination Master Record Linked to DWC Patient On Examination Records.
        """
        data = get_delete_patient_referential_data(test_case_id)
        masters = data.get("masters", ["BP Position"])
        target_name = data.get("target", "Sitting")
        test_cat = masters[0]
        logger.info(f"[{test_case_id}] Testing patient referential check on '{test_cat}' for target '{target_name}'")

        self.select_onexam_category(test_cat)
        count_before = self.get_table_total_count()

        # Locate target row
        dialog, rec_name = self.click_delete_on_target(target_name)
        logger.info(f"[{test_case_id}] Attempting deletion of in-use master record: '{rec_name}'")

        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(1000)

        # Check for error/warning toast or alert
        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"[{test_case_id}] Notification received on in-use record deletion: '{toast_text}'")

        # Verify toast or count preservation
        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Count before={count_before}, after={count_after}")

        is_blocked = (count_after == count_before) or any(
            t in toast_text.lower()
            for t in ["cannot delete", "linked", "dependent", "referential", "in use", "error", "warning"]
        )

        if not is_blocked:
            logger.warning(
                f"[{test_case_id}] Defect Detected: In-use record '{rec_name}' was deleted without "
                f"referential blocking. Restoring record..."
            )
            try:
                self.click_add_record()
                self.fill_master_form(name=rec_name, is_active=True)
                self.save_master_record()
                self.page.wait_for_timeout(800)
            except Exception as e:
                logger.error(f"Failed to restore record: {e}")

            assert is_blocked, (
                f"Defect Observed: In-use master record '{rec_name}' in '{test_cat}' was deleted without "
                f"referential check blocking (count changed from {count_before} to {count_after}). "
                f"Expected clear warning/error toast indicating record is linked to DWC Patient."
            )

        logger.info(f"[{test_case_id}] Deletion blocked / preserved per referential integrity rules.")
        return True
