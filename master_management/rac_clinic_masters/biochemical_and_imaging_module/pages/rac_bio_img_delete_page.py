"""
RAC Clinic Masters - Biochemical & Imaging DELETE Page Object Model.
Implements TC-BIO-DEL-POS-01, TC-IMG-DEL-POS-01..02, and TC-IMG-DEL-NEG-01
using disposable records so existing clinical seed data remains untouched.
"""
import time
from playwright.sync_api import Page, expect

from .rac_bio_img_base_page import RacBioImgBasePage
from ..rac_bio_img_data import get_bio_img_delete_payload

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacBioImgDeletePage")


class RacBioImgDeletePage(RacBioImgBasePage):
    """Coordinates all DELETE workflows under RAC BIOCHEMICAL & IMAGING (10)."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _delete_disposable_master(self, submodule: str, base_name: str, extra_freq: str = "30") -> bool:
        """Creates a disposable standalone record, deletes it via UI confirm, and verifies removal."""
        unique_name = f"{base_name}_{int(time.time()) % 100000}"
        self.select_bio_img_submodule(submodule)

        self.click_add_record()
        self.fill_bio_img_modal(primary_value=unique_name, frequency_value=extra_freq, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        count_before = self.get_table_total_count()
        self.click_delete_on_row(target_text=unique_name)
        self.confirm_delete()
        self.clear_table_search()

        count_after = self.get_table_total_count()
        assert count_after == count_before - 1, (
            f"[{submodule}] Expected count decrement {count_before} -> {count_before - 1}, got {count_after}"
        )
        self.search_table(unique_name)
        assert self.page.locator(f".ant-table-tbody tr:has-text('{unique_name}')").count() == 0
        self.clear_table_search()
        return True

    # ==================== POSITIVE DELETE FLOWS ====================

    def delete_unlinked_biochemical_report(self, test_case_id: str) -> bool:
        """TC-BIO-DEL-POS-01: Delete disposable unlinked Biochemical Report and verify count decreases."""
        data = get_bio_img_delete_payload(test_case_id)
        base_name = data["target_record"] or "QA_Temp_Bio_Report_Delete"
        return self._delete_disposable_master(data["submodule"], base_name)

    def delete_unlinked_imaging_anatomy(self, test_case_id: str) -> bool:
        """TC-IMG-DEL-POS-01: Delete disposable unlinked Imaging Anatomy record cleanly."""
        data = get_bio_img_delete_payload(test_case_id)
        base_name = data["target_record"] or "QA_Temp_Anatomy_Delete"
        return self._delete_disposable_master(data["submodule"], base_name)

    def delete_disease_diagnostic_mapping_only(self, test_case_id: str) -> bool:
        """
        TC-IMG-DEL-POS-02: Create disposable Disease Diagnostic Test mapping, delete it,
        and confirm mapping row is removed while underlying Biochemical Report remains intact.
        """
        data = get_bio_img_delete_payload(test_case_id)
        sm = data["submodule"]
        bio_sm = "Biochemical Report"
        ts = int(time.time()) % 100000
        bio_name = f"QA_Temp_MapBio_{ts}"

        # 1. Create a disposable Biochemical Report to pair cleanly
        self.select_bio_img_submodule(bio_sm)
        self.click_add_record()
        self.fill_bio_img_modal(primary_value=bio_name, frequency_value="30", is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        mapped_disease = ""
        try:
            self.select_bio_img_submodule(sm)
            self.click_add_record()
            diseases = self.get_dropdown_options("disease_type_id")
            self.cancel_modal()

            for cand in diseases[:10]:
                self.search_table(cand)
                if self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{cand}')").count() == 0:
                    mapped_disease = cand
                    break
            self.clear_table_search()
            assert mapped_disease, "No unmapped Disease option found for disposable mapping deletion test"

            before_count = self.get_table_total_count()
            self.click_add_record()
            self.fill_bio_img_modal(
                disease_value=mapped_disease,
                bio_report_value=bio_name,
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            count_with_mapping = self.get_table_total_count()
            assert count_with_mapping == before_count + 1

            # Delete mapping and verify mapping removed without deleting underlying bio_name master
            self.click_delete_on_row(target_text=mapped_disease)
            self.confirm_delete()
            self.clear_table_search()

            count_after_del = self.get_table_total_count()
            assert count_after_del == before_count, (
                f"Expected mapping count restored to {before_count}, got {count_after_del}"
            )

            self.select_bio_img_submodule(bio_sm)
            self.verify_row_details([bio_name, "Active"])
            return True
        finally:
            if mapped_disease:
                self.cleanup_record(sm, mapped_disease)
            self.cleanup_record(bio_sm, bio_name)

    # ==================== NEGATIVE DELETE FLOWS ====================

    def verify_cancel_delete_keeps_record(self, test_case_id: str) -> bool:
        """TC-IMG-DEL-NEG-01: Open Delete prompt on active record and click Cancel; record stays intact."""
        data = get_bio_img_delete_payload(test_case_id)
        sm = data["submodule"]
        if sm == "Imaging Masters":
            sm = "Imaging Modality"
        self.select_bio_img_submodule(sm)

        before_count = self.get_table_total_count()
        target = data["target_record"]
        use_target = False
        if target:
            self.search_table(target)
            use_target = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target}')").count() > 0
            if not use_target:
                self.clear_table_search()

        dialog = self.click_delete_on_row(target_text=target if use_target else None, use_search=False)
        expect(dialog).to_be_visible(timeout=5000)
        self.cancel_delete()
        self.clear_table_search()

        after_count = self.get_table_total_count()
        assert after_count == before_count, (
            f"Expected count unchanged ({before_count}) after canceling deletion, got {after_count}"
        )
        return True
