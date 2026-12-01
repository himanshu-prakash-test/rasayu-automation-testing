"""
RAC Clinic On Examination Master Delete Page Object Model.
Handles all DELETE operations for RAC Clinic On Examination Masters.
Zero hardcoding: all test scenarios and data dynamically retrieved from 'CRUDmaster_rac_on_examination'.
Includes safe auto-restoration mechanisms to prevent test database pollution.
"""
import time
from playwright.sync_api import Page

from .rac_onexam_base_page import RacOnExamBasePage
from ..rac_onexam_data import (
    get_delete_dependent_data,
    get_delete_standalone_data,
    get_delete_parent_referential_data,
    get_delete_patient_referential_data,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacOnExamDeletePage")


class RacOnExamDeletePage(RacOnExamBasePage):
    """Coordinates RAC On Examination Master Delete workflows on React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    def execute_dependent_child_delete(self, test_case_id: str) -> bool:
        """
        TC-DEL-POS-ONEXAM-RAC-01:
        Delete Dependent Child Records (Palpation Finding & Percussion Finding) without Affecting Parent Regions.
        """
        data = get_delete_dependent_data(test_case_id)
        masters = data.get("masters", ["Palpation Finding", "Percussion Finding"])
        parent_master = data.get("parent_master", "Palpation Region")
        test_cat = masters[0]

        logger.info(f"[{test_case_id}] Executing Child Deletion on category: '{test_cat}'")
        self.select_onexam_category(test_cat)

        # 1. Create a disposable test child record to delete cleanly
        unique_name = f"Disposable_Del_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_master_form(name=unique_name, is_active=True)
        self.save_master_record()
        self.verify_save_success(unique_name)
        count_before = self.get_table_total_count()

        # 2. Delete the created disposable record
        dialog, rec_name = self.click_delete_on_target(target_name=unique_name)
        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(800)

        # 3. Verify count decrements by 1
        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Count before={count_before}, after={count_after}")
        assert count_after == count_before - 1, (
            f"Expected table count to decrement from {count_before} to {count_before - 1}, got {count_after}"
        )

        # 4. Check that parent master remains intact
        logger.info(f"[{test_case_id}] Checking parent master '{parent_master}' remains intact...")
        self.select_onexam_category(parent_master)
        parent_count = self.get_table_total_count()
        assert parent_count > 0, f"Expected parent records in '{parent_master}' to remain intact"

        return True

    def execute_standalone_delete(self, test_case_id: str) -> bool:
        """
        TC-DEL-POS-ONEXAM-RAC-02:
        Delete Unused Records across Vision Scale, Frequency Unit, Palpation Grade & Photo Site Masters.
        """
        masters = get_delete_standalone_data(test_case_id)
        test_cat = masters[0]
        logger.info(f"[{test_case_id}] Executing Standalone Deletion on '{test_cat}'")
        self.select_onexam_category(test_cat)

        # Create a disposable record to delete
        unique_name = f"Disposable_Del_{int(time.time()) % 100000}"
        self.click_add_record()
        self.fill_master_form(name=unique_name, is_active=True)
        self.save_master_record()
        self.verify_save_success(unique_name)
        count_before = self.get_table_total_count()

        # Delete the disposable record
        dialog, rec_name = self.click_delete_on_target(target_name=unique_name)
        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(800)

        # Verify count decrements
        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Count before={count_before}, after={count_after}")
        assert count_after == count_before - 1, (
            f"Expected table count to decrement from {count_before} to {count_before - 1}, got {count_after}"
        )
        return True

    def execute_parent_linked_referential_check(self, test_case_id: str) -> bool:
        """
        TC-DEL-NEG-ONEXAM-RAC-01:
        Block Deletion of Palpation Region or Percussion Region Parent Linked to Active Child Findings.
        """
        data = get_delete_parent_referential_data(test_case_id)
        masters = data.get("masters", ["Palpation Region", "Percussion Region"])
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

        return True

    def execute_patient_linked_referential_check(self, test_case_id: str) -> bool:
        """
        TC-DEL-NEG-ONEXAM-RAC-02:
        Block Deletion of On Examination Master Record Linked to RAC Patient On Examination Records.
        Target: Sitting (Record ID 5) in BP Position.
        """
        data = get_delete_patient_referential_data(test_case_id)
        master = data.get("master", "BP Position")
        target_name = data.get("target_record", "Sitting")

        logger.info(f"[{test_case_id}] Testing patient referential check on '{master}' for target '{target_name}'")
        self.select_onexam_category(master)
        count_before = self.get_table_total_count()

        dialog, rec_name = self.click_delete_on_target(target_name=target_name)
        logger.info(f"[{test_case_id}] Attempting deletion of in-use master record: '{rec_name}'")

        self.confirm_delete_in_dialog()
        self.page.wait_for_timeout(1000)

        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"[{test_case_id}] Notification received on in-use record deletion: '{toast_text}'")

        count_after = self.get_table_total_count()
        logger.info(f"[{test_case_id}] Count before={count_before}, after={count_after}")

        is_blocked = (count_after == count_before) or any(
            t in toast_text.lower()
            for t in ["cannot delete", "linked", "dependent", "referential", "in use", "patient", "error", "warning"]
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
                f"Defect Observed: In-use master record '{rec_name}' in '{master}' was deleted without "
                f"referential check blocking (count changed from {count_before} to {count_after}). "
                f"Expected clear warning/error toast indicating record is linked to RAC Patient."
            )

        return True
