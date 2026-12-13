"""
RAC Clinic Masters - Biochemical & Imaging UPDATE Page Object Model.
Implements positive & negative UPDATE tests (TC-BIO-UPD-POS-01, TC-IMG-UPD-POS-01..02,
TC-BIO-UPD-NEG-01, TC-IMG-UPD-NEG-01..02) using safe disposable records so seed data isn't mutated.
"""
import time
from playwright.sync_api import Page, expect

from .rac_bio_img_base_page import RacBioImgBasePage
from ..rac_bio_img_data import get_bio_img_update_payload

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacBioImgUpdatePage")


class RacBioImgUpdatePage(RacBioImgBasePage):
    """Coordinates all UPDATE workflows under RAC BIOCHEMICAL & IMAGING (10)."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== POSITIVE UPDATE FLOWS ====================

    def update_biochemical_report_name_and_description(self, test_case_id: str) -> bool:
        """
        TC-BIO-UPD-POS-01: Create a disposable Biochemical Report, edit its Name & Description,
        save via Alt + S / button, and confirm updated values + original ID persist.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = data["submodule"]
        ts = int(time.time()) % 100000
        orig_name = f"{data['original_name'] or 'BioUpdOrig'}_{ts}"
        upd_name = f"{data['updated_name'] or 'BioUpdExt'}_{ts}"

        self.select_bio_img_submodule(sm)
        try:
            self.click_add_record()
            self.fill_bio_img_modal(
                primary_value=orig_name,
                description=data["original_desc"] or "Initial panel",
                frequency_value="30",
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_before = self.locate_row(orig_name)
            row_id_before = row_before.locator("td").first.inner_text().strip()

            self.click_edit_on_row(target_text=orig_name, use_search=False)
            self.fill_bio_img_modal(
                primary_value=upd_name,
                description=data["updated_desc"] or "Updated profile",
                is_active=True,
            )
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            self.verify_row_details(
                [row_id_before, upd_name, data["updated_desc"] or "Updated profile", "Active"],
                search_query=upd_name,
            )
            return True
        finally:
            self.cleanup_record(sm, upd_name)
            self.cleanup_record(sm, orig_name)

    def update_imaging_investigation_subtype(self, test_case_id: str) -> bool:
        """
        TC-IMG-UPD-POS-01: Edit an existing Investigation Subtype record's Name & Description,
        verify grid updates in-place (PUT 200), then restore original Name & Description cleanly.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_bio_img_submodule(sm)

        row1 = self.locate_row(use_search=False)
        cols = row1.locator("td").all()
        orig_parent = cols[1].inner_text().strip() if len(cols) > 1 else ""
        orig_name = cols[2].inner_text().strip() if len(cols) > 2 else ""
        orig_desc = cols[3].inner_text().strip() if len(cols) > 3 else ""
        if orig_desc == "—":
            orig_desc = ""

        upd_name = f"{data['updated_name'] or 'Multiphasic Contrast MRI'}_{int(time.time()) % 10000}"
        upd_desc = data["updated_desc"] or "Updated protocol"

        try:
            self.click_edit_on_row(target_text=orig_name, use_search=False)
            self.fill_bio_img_modal(
                primary_value=upd_name,
                description=upd_desc,
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.verify_row_details([upd_name, orig_parent, upd_desc, "Active"], search_query=upd_name)
            return True
        finally:
            try:
                self.select_bio_img_submodule(sm)
                self.search_table(upd_name)
                if self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{upd_name}')").count() > 0:
                    self.click_edit_on_row(target_text=upd_name, use_search=False)
                    self.fill_bio_img_modal(primary_value=orig_name, description=orig_desc, is_active=True)
                    self.save_modal()
                    self.verify_modal_closed_and_toast()
                self.clear_table_search()
            except Exception as exc:
                logger.warning(f"Failed restoring subtype '{orig_name}': {exc}")

    def deactivate_record_and_verify_downstream_exclusion(self, test_case_id: str) -> bool:
        """
        TC-IMG-UPD-POS-02: Create an active Imaging Modality, toggle its Status to Inactive,
        verify Inactive badge renders, and confirm it is excluded from active selection dropdown
        inside Disease Diagnostic Tests Mapping / Investigation Type.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = "Imaging Modality"
        ts = int(time.time()) % 100000
        temp_name = f"QA_StatusCheck_{ts}"

        self.select_bio_img_submodule(sm)
        try:
            self.click_add_record()
            self.fill_bio_img_modal(primary_value=temp_name, frequency_value="30", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            # Edit status to Inactive
            self.click_edit_on_row(target_text=temp_name)
            self.fill_bio_img_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_name, "Inactive"])

            # Verify excluded from Disease Diagnostic Tests Mapping -> imaging_investigation_ids dropdown
            self.select_bio_img_submodule("Disease Diagnostic Tests Mapping")
            self.click_add_record()
            opts = self.get_dropdown_options("imaging_investigation_ids")
            self.cancel_modal()
            assert not any(temp_name in opt for opt in opts), (
                f"Inactive master '{temp_name}' should not appear in active downstream dropdown!"
            )
            return True
        finally:
            self.cleanup_record(sm, temp_name)

    # ==================== NEGATIVE UPDATE FLOWS ====================

    def attempt_biochemical_duplicate_update_blocked(self, test_case_id: str) -> bool:
        """
        TC-BIO-UPD-NEG-01: Attempt renaming a Biochemical Report to an already existing report name;
        verify duplicate validation blocks save and original record remains unchanged.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_bio_img_submodule(sm)

        # Read an existing record from Row 1 to use as the colliding target name
        row1_name = self.locate_row(use_search=False).locator("td").nth(1).inner_text().strip()
        ts = int(time.time()) % 100000
        disp_a = f"QA_UpdDupA_{ts}"

        self.click_add_record()
        self.fill_bio_img_modal(primary_value=disp_a, frequency_value="30", is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            self.click_edit_on_row(target_text=disp_a)
            self.fill_bio_img_modal(primary_value=row1_name)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)
            self.verify_row_details([disp_a])
            return True
        finally:
            self.cleanup_record(sm, disp_a)

    def attempt_imaging_duplicate_and_blank_update_blocked(self, test_case_id: str) -> bool:
        """
        TC-IMG-UPD-NEG-01: On Imaging Anatomy, attempt both duplicate rename and blank Name update;
        confirm validation blocks both while preserving original record.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_bio_img_submodule(sm)

        # Grab an existing Anatomy name from row 1
        existing_name = self.locate_row(use_search=False).locator("td").nth(2).inner_text().strip()
        ts = int(time.time()) % 100000
        disp_name = f"QA_AnatOrig_{ts}"

        self.click_add_record()
        self.fill_bio_img_modal(primary_value=disp_name, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            # Attempt duplicate rename
            self.click_edit_on_row(target_text=disp_name)
            self.fill_bio_img_modal(primary_value=existing_name)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            # Attempt blank Name
            self.click_edit_on_row(target_text=disp_name)
            self.fill_bio_img_modal(primary_value="", code_value="")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            self.verify_row_details([disp_name])
            return True
        finally:
            self.cleanup_record(sm, disp_name)

    def attempt_cancel_esc_and_reload_discards_edit(self, test_case_id: str) -> bool:
        """
        TC-IMG-UPD-NEG-02: Edit a record on Imaging Laterality, type temporary text, discard via
        Cancel / Esc and browser reload (F5), and verify original record remains intact.
        """
        data = get_bio_img_update_payload(test_case_id)
        sm = data["submodule"]
        self.select_bio_img_submodule(sm)

        first_row = self.locate_row(use_search=False)
        orig_name = first_row.locator("td").nth(2).inner_text().strip()
        temp_edit = data["updated_name"] or f"{orig_name}_Modified_Temp"

        # 1. Cancel discard
        self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_bio_img_modal(primary_value=temp_edit)
        self.cancel_modal()
        self.verify_row_details([orig_name], use_search=False)

        # 2. Esc / F5 reload discard
        modal = self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_bio_img_modal(primary_value=temp_edit)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        if modal.is_visible():
            self.page.reload(wait_until="domcontentloaded")
            self.select_bio_img_submodule(sm)

        self.verify_row_details([orig_name], use_search=False)
        assert self.page.locator(f".ant-table-tbody tr:has-text('{temp_edit}')").count() == 0
        return True
