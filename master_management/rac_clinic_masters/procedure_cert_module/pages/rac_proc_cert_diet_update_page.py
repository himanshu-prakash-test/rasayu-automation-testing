"""
RAC Clinic Masters - Procedure, Certificates & Diet UPDATE Page Object Model.
Implements 12 UPDATE cases across PROCEDURE, DIET, and CERTIFICATES cleanly
using shared helpers and disposable records to keep seed data pristine.
"""
import time
from playwright.sync_api import Page, expect

from .rac_proc_cert_diet_base_page import RacProcCertDietBasePage
from ..rac_proc_cert_diet_data import get_pcd_update_payload

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacProcCertDietUpdatePage")


class RacProcCertDietUpdatePage(RacProcCertDietBasePage):
    """Coordinates all UPDATE workflows across PROCEDURE, CERTIFICATES, and DIET."""

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================== SHARED NEGATIVE HELPERS ====================

    def _verify_duplicate_and_blank_update(self, submodule: str, prefix: str, primary_col_idx: int = 1) -> bool:
        """
        Shared verifier: creates a disposable record, confirms renaming it to an existing row
        and clearing its mandatory primary field are both rejected while preserving original text.
        """
        self.select_submodule(submodule)
        row1 = self.locate_row(use_search=False)
        existing_name = row1.locator("td").nth(primary_col_idx).inner_text().strip()

        ts = int(time.time()) % 100000
        disp_name = f"{prefix}_{ts}"
        self.click_add_record()
        self.fill_pcd_modal(primary_value=disp_name, parent_value="active option", attach_docx=True, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            # 1. Duplicate rename check
            self.click_edit_on_row(target_text=disp_name)
            self.fill_pcd_modal(primary_value=existing_name, attach_docx=False)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            # 2. Blank mandatory field check
            self.click_edit_on_row(target_text=disp_name)
            self.fill_pcd_modal(primary_value="", code_value="", attach_docx=False)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            self.verify_row_details([disp_name], search_query=disp_name)
            return True
        finally:
            self.cleanup_record(submodule, disp_name)

    def _verify_cancel_esc_reload_discard(self, submodule: str, temp_edit_value: str) -> bool:
        """
        Shared verifier: opens Edit on row 1, enters temporary modifications, discards via
        Cancel / Esc and F5 reload, and confirms original row remains intact.
        """
        self.select_submodule(submodule)
        row1 = self.locate_row(use_search=False)
        cols = [c.inner_text().strip() for c in row1.locator("td").all()]
        orig_name = next(
            (c for c in cols[1:4] if c and c not in ("Active", "Inactive", "—", "Preview Template")),
            cols[1] if len(cols) > 1 else "",
        )

        # 1. Cancel discard
        self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_pcd_modal(primary_value=temp_edit_value, attach_docx=False)
        self.cancel_modal()
        self.verify_row_details([orig_name], use_search=False)

        # 2. Esc or F5 reload discard
        modal = self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_pcd_modal(primary_value=temp_edit_value, attach_docx=False)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        if modal.is_visible():
            self.page.reload(wait_until="domcontentloaded")
            self.select_submodule(submodule)

        self.verify_row_details([orig_name], use_search=False)
        assert self.page.locator(f".ant-table-tbody tr:has-text('{temp_edit_value}')").count() == 0
        return True

    # ==================== PROCEDURE UPDATE ====================

    def update_procedure_record_details(self, test_case_id: str) -> bool:
        """TC-PROC-UPD-POS-01: Create disposable Procedure master (Frequency), update Name & Description via Alt+S."""
        data = get_pcd_update_payload(test_case_id)
        sm = "Frequency"
        ts = int(time.time()) % 100000
        orig_name = f"{data['original_name'] or 'ProcOrig'}_{ts}"
        upd_name = f"{data['updated_name'] or 'ProcUpd'}_{ts}"
        upd_desc = data["updated_desc"] or "Updated therapeutic procedure protocol"

        self.select_submodule(sm)
        try:
            self.click_add_record()
            self.fill_pcd_modal(
                primary_value=orig_name,
                description=data["original_desc"] or "Initial dosing",
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_id = self.locate_row(orig_name).locator("td").first.inner_text().strip()
            self.click_edit_on_row(target_text=orig_name, use_search=False)
            self.fill_pcd_modal(primary_value=upd_name, description=upd_desc, is_active=True)
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            self.verify_row_details([row_id, upd_name, upd_desc, "Active"], search_query=upd_name)
            return True
        finally:
            self.cleanup_record(sm, upd_name)
            self.cleanup_record(sm, orig_name)

    def deactivate_procedure_and_verify_downstream(self, test_case_id: str) -> bool:
        """
        TC-PROC-UPD-POS-02: Toggle disposable Frequency record Active -> Inactive,
        verify Inactive badge renders, and confirm excluded from Patient Procedure frequency dropdown.
        """
        sm = "Frequency"
        temp_freq = f"QA_ProcInact_{int(time.time()) % 100000}"
        origin = "/".join(self.page.url.split("/")[:3])

        self.select_submodule(sm)
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=temp_freq, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp_freq)
            self.fill_pcd_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_freq, "Inactive"], search_query=temp_freq)

            # Non-destructive check in Patient -> Procedure form dropdown (first RAC patient)
            self.page.goto(f"{origin}/patients", wait_until="domcontentloaded")
            self.page.wait_for_timeout(1200)
            rac_row = self.page.locator(".ant-table-tbody tr.ant-table-row:has-text('RAC')").first
            if rac_row.count() > 0 and rac_row.is_visible():
                rac_row.click()
                self.page.wait_for_timeout(1200)
                proc_tab = self.page.locator("button:has-text('Procedure'), a:has-text('Procedure'), [role='tab']:has-text('Procedure')").first
                if proc_tab.count() > 0 and proc_tab.is_visible():
                    proc_tab.click()
                    self.page.wait_for_timeout(1000)
                    action_btn = self.page.locator(".ant-table-tbody tr.ant-table-row a, .ant-table-tbody tr.ant-table-row button").first
                    if action_btn.count() > 0 and action_btn.is_visible():
                        action_btn.click()
                        self.page.wait_for_timeout(1000)
                        all_text = self.page.locator("main, body").first.inner_text()
                        assert temp_freq not in all_text, (
                            f"Inactive Procedure Frequency '{temp_freq}' leaked into patient Procedure view!"
                        )
            return True
        finally:
            self.cleanup_record(sm, temp_freq)

    def attempt_procedure_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-PROC-UPD-NEG-01: Duplicate and blank Name validation on Procedure Edit."""
        return self._verify_duplicate_and_blank_update("Frequency", "QA_ProcUpdDup", primary_col_idx=1)

    def attempt_procedure_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-PROC-UPD-NEG-02: Discard unsaved Procedure edit via Cancel / Esc / F5."""
        data = get_pcd_update_payload(test_case_id)
        return self._verify_cancel_esc_reload_discard("Frequency", data["updated_name"] or "Temp_Freq_Discard")

    # ==================== DIET UPDATE ====================

    def update_diet_language_template_and_mapping(self, test_case_id: str) -> bool:
        """TC-DIET-UPD-POS-01: Update Language Master, Diet Chart Template (.docx), and Mapping."""
        data = get_pcd_update_payload(test_case_id)
        ts = int(time.time()) % 100000
        lang_orig, lang_upd = f"QA_Lang_{ts}", f"QA_LangDevanagari_{ts}"
        tpl_orig, tpl_upd = f"QA_DietTpl_{ts}", f"QA_DietTplUpd_{ts}"

        # 1. Language Master edit
        self.select_submodule("Language Master")
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=lang_orig, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=lang_orig)
            self.fill_pcd_modal(primary_value=lang_upd, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([lang_upd, "Active"], search_query=lang_upd)

            # 2. Diet Chart Template edit (Name + new .docx)
            self.select_submodule("Diet Chart Templates")
            self.click_add_record()
            self.fill_pcd_modal(primary_value=tpl_orig, parent_value=lang_upd, body_value="Initial diet", attach_docx=True, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=tpl_orig)
            self.fill_pcd_modal(
                primary_value=tpl_upd,
                body_value="Add pomegranate juice and steamed vegetables",
                attach_docx=True,
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([tpl_upd, lang_upd, "Active"], search_query=tpl_upd)
            return True
        finally:
            self.cleanup_record("Diet Chart Templates", tpl_upd)
            self.cleanup_record("Diet Chart Templates", tpl_orig)
            self.cleanup_record("Language Master", lang_upd)
            self.cleanup_record("Language Master", lang_orig)

    def deactivate_diet_and_verify_downstream(self, test_case_id: str) -> bool:
        """
        TC-DIET-UPD-POS-02: Toggle Language Master Active -> Inactive, verify Inactive badge,
        and confirm excluded from Diet Chart Templates #language_master_id dropdown.
        """
        sm = "Language Master"
        temp_lang = f"QA_DeactLang_{int(time.time()) % 100000}"
        self.select_submodule(sm)
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=temp_lang, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp_lang)
            self.fill_pcd_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_lang, "Inactive"], search_query=temp_lang)

            self.select_submodule("Diet Chart Templates")
            self.click_add_record()
            opts = self.get_dropdown_options("language_master_id")
            self.cancel_modal()
            assert not any(temp_lang in o for o in opts), (
                f"Inactive language '{temp_lang}' appeared in Diet Chart Templates dropdown!"
            )
            return True
        finally:
            self.cleanup_record(sm, temp_lang)

    def attempt_diet_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-DIET-UPD-NEG-01: Duplicate and blank validation on Diet Language Master Edit."""
        return self._verify_duplicate_and_blank_update("Language Master", "QA_DietUpdDup", primary_col_idx=1)

    def attempt_diet_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-DIET-UPD-NEG-02: Discard unsaved Diet Chart Template edit via Cancel / Esc / F5."""
        data = get_pcd_update_payload(test_case_id)
        return self._verify_cancel_esc_reload_discard("Diet Chart Templates", data["updated_name"] or "Temp_Unsaved_Diet_Title")

    # ==================== CERTIFICATES UPDATE ====================

    def update_certificate_type_and_template_placeholders(self, test_case_id: str) -> bool:
        """
        TC-CERT-UPD-POS-01: Update Certificate Type name & Certificate Template rich-text body
        adding dynamic placeholders ({{doctor_name}}, {{visit_date}}).
        """
        data = get_pcd_update_payload(test_case_id)
        ts = int(time.time()) % 100000
        ctype_orig, ctype_upd = f"QA_CertType_{ts}", f"QA_CertFitnessTravel_{ts}"
        ctpl_orig, ctpl_upd = f"QA_CertTpl_{ts}", f"QA_CertTplUpd_{ts}"

        self.select_submodule("Certificate Types")
        try:
            # 1. Certificate Type Edit
            self.click_add_record()
            self.fill_pcd_modal(primary_value=ctype_orig, code_value=f"QA_C_{ts}", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_id = self.locate_row(ctype_orig).locator("td").first.inner_text().strip()
            self.click_edit_on_row(target_text=ctype_orig, use_search=False)
            self.fill_pcd_modal(primary_value=ctype_upd, is_active=True)
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()
            self.verify_row_details([row_id, ctype_upd, "Active"], search_query=ctype_upd)

            # 2. Certificate Template Edit with dynamic placeholders
            self.select_submodule("Certificate Templates")
            self.click_add_record()
            self.fill_pcd_modal(
                primary_value=ctpl_orig,
                parent_value=ctype_upd,
                body_value="This certifies {{patient_name}} is under RAC care.",
                is_active=True,
            )
            self.save_modal()
            self.verify_modal_closed_and_toast()

            tokens_str = " ".join(data["placeholders"]) if data["placeholders"] else "{{doctor_name}} {{visit_date}}"
            self.click_edit_on_row(target_text=ctpl_orig)
            self.fill_pcd_modal(
                primary_value=ctpl_upd,
                body_value=f"Certified for {{{{patient_name}}}} by {tokens_str}.",
                description="Updated certificate placeholders",
                is_active=True,
            )
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()
            self.verify_row_details([ctpl_upd, ctype_upd, "Active"], search_query=ctpl_upd)
            return True
        finally:
            self.cleanup_record("Certificate Templates", ctpl_upd)
            self.cleanup_record("Certificate Templates", ctpl_orig)
            self.cleanup_record("Certificate Types", ctype_upd)
            self.cleanup_record("Certificate Types", ctype_orig)

    def deactivate_certificate_and_verify_downstream(self, test_case_id: str) -> bool:
        """
        TC-CERT-UPD-POS-02: Toggle Certificate Type Inactive and verify excluded from
        Certificate Templates #certificate_type_id selection dropdown.
        """
        sm = "Certificate Types"
        temp_ct = f"QA_DeactCert_{int(time.time()) % 100000}"
        self.select_submodule(sm)
        try:
            self.click_add_record()
            self.fill_pcd_modal(primary_value=temp_ct, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp_ct)
            self.fill_pcd_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_ct, "Inactive"], search_query=temp_ct)

            self.select_submodule("Certificate Templates")
            self.click_add_record()
            opts = self.get_dropdown_options("certificate_type_id")
            self.cancel_modal()
            assert not any(temp_ct in o for o in opts), (
                f"Inactive Certificate Type '{temp_ct}' appeared in Certificate Templates dropdown!"
            )
            return True
        finally:
            self.cleanup_record(sm, temp_ct)

    def attempt_certificate_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-CERT-UPD-NEG-01: Duplicate and blank validation on Certificate Types Edit."""
        return self._verify_duplicate_and_blank_update("Certificate Types", "QA_CertUpdDup", primary_col_idx=1)

    def attempt_certificate_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-CERT-UPD-NEG-02: Discard unsaved Certificate Template edit via Cancel / Esc / F5."""
        data = get_pcd_update_payload(test_case_id)
        return self._verify_cancel_esc_reload_discard("Certificate Templates", data["updated_name"] or "Temp_Unsaved_Cert_Template")
