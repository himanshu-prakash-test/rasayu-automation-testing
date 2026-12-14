"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires UPDATE Page Object Model.
Implements all 12 UPDATE cases across AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES.
"""
import time
from playwright.sync_api import Page

from .rac_ayu_cc_ques_base_page import RacAyuCcQuesBasePage
from ..rac_ayu_cc_ques_data import get_acq_update_payload


class RacAyuCcQuesUpdatePage(RacAyuCcQuesBasePage):
    """Coordinates all UPDATE workflows under AYURVEDIC, CASE CLOSURE, and QUESTIONNAIRES."""

    def __init__(self, page: Page):
        super().__init__(page)

    def _verify_duplicate_and_blank_update(
        self,
        submodule: str,
        domain: str,
        prefix: str,
        primary_col_idx: int = 1,
        is_code: bool = False,
    ) -> bool:
        """Creates a disposable record, validates duplicate rename & blank clear both fail cleanly."""
        self.select_submodule(submodule, domain=domain)
        row1 = self.locate_row(use_search=False)
        existing_name = row1.locator("td").nth(primary_col_idx).inner_text().strip()

        ts = int(time.time()) % 100000
        disp_name = f"{prefix}_{ts}"
        self.click_add_record()
        if is_code:
            self.fill_acq_modal(code_value=disp_name, is_active=True)
        else:
            self.fill_acq_modal(primary_value=disp_name, is_active=True)
        self.save_modal()
        self.verify_modal_closed_and_toast()

        try:
            self.click_edit_on_row(target_text=disp_name)
            if is_code:
                self.fill_acq_modal(code_value=existing_name)
            else:
                self.fill_acq_modal(primary_value=existing_name)
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            self.click_edit_on_row(target_text=disp_name)
            if is_code:
                self.fill_acq_modal(code_value="")
            else:
                self.fill_acq_modal(primary_value="")
            self.save_modal()
            self.verify_validation_blocked(close_after=True)

            self.verify_row_details([disp_name], search_query=disp_name)
            return True
        finally:
            self.cleanup_record(submodule, disp_name, domain=domain)

    def _verify_cancel_esc_reload_discard(self, submodule: str, domain: str, temp_edit_value: str) -> bool:
        """Opens Edit on row 1, modifies value, discards via Cancel / Esc / F5, confirms unchanged."""
        self.select_submodule(submodule, domain=domain)
        row1 = self.locate_row(use_search=False)
        cols = [c.inner_text().strip() for c in row1.locator("td").all()]
        orig_name = next((c for c in cols[1:3] if c and c not in ("Active", "Inactive", "—")), cols[1])

        self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_acq_modal(primary_value=temp_edit_value)
        self.cancel_modal()
        self.verify_row_details([orig_name], use_search=False)

        modal = self.click_edit_on_row(target_text=orig_name, use_search=False)
        self.fill_acq_modal(primary_value=temp_edit_value)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        if modal.is_visible():
            self.page.reload(wait_until="domcontentloaded")
            self.select_submodule(submodule, domain=domain)

        self.verify_row_details([orig_name], use_search=False)
        assert self.page.locator(f".ant-table-tbody tr:has-text('{temp_edit_value}')").count() == 0
        return True

    # ==================== AYURVEDIC UPDATE ====================

    def update_line_of_treatment(self, test_case_id: str) -> bool:
        """TC-AYU-UPD-POS-01: Update Line of Treatment Name & Description preserving ID."""
        data = get_acq_update_payload(test_case_id)
        sm = "Line of Treatment"
        ts = int(time.time()) % 100000
        orig = f"{data['original_name'] or 'AyuOrig'}_{ts}"
        upd = f"{data['updated_name'] or 'Rasayana & Shamana'}_{ts}"
        upd_desc = data["updated_desc"] or "Rejuvenative and palliative oncology care"

        self.select_submodule(sm, domain="AYURVEDIC")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=orig, description="Initial protocol", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_id = self.locate_row(orig).locator("td").first.inner_text().strip()
            self.click_edit_on_row(target_text=orig, use_search=False)
            self.fill_acq_modal(primary_value=upd, description=upd_desc, is_active=True)
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            self.verify_row_details([row_id, upd, upd_desc, "Active"], search_query=upd)
            return True
        finally:
            self.cleanup_record(sm, upd, domain="AYURVEDIC")
            self.cleanup_record(sm, orig, domain="AYURVEDIC")

    def deactivate_ayurvedic_and_verify_downstream(self, test_case_id: str) -> bool:
        """TC-AYU-UPD-POS-02: Toggle Line of Treatment Inactive & verify downstream Chikitsa dropdown."""
        sm = "Line of Treatment"
        temp = f"QA_DeactAyu_{int(time.time()) % 100000}"
        origin = "/".join(self.page.url.split("/")[:3])
        self.select_submodule(sm, domain="AYURVEDIC")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=temp, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp)
            self.fill_acq_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp, "Inactive"], search_query=temp)

            # Check RAC Patient -> Ayurvedic -> Add Chikitsa modal if available
            self.page.goto(f"{origin}/patients", wait_until="domcontentloaded")
            self.page.wait_for_timeout(1200)
            rac_row = self.page.locator(".ant-table-tbody tr.ant-table-row:has-text('RAC')").first
            if rac_row.count() > 0 and rac_row.is_visible():
                rac_row.click()
                self.page.wait_for_timeout(1200)
                tab = self.page.locator("a:has-text('Ayurvedic'), button:has-text('Ayurvedic')").first
                if tab.count() > 0 and tab.is_visible():
                    tab.click()
                    self.page.wait_for_timeout(900)
                    add_btn = self.page.locator("main button:has-text('Add Chikitsa')").first
                    if add_btn.count() > 0 and add_btn.is_visible():
                        add_btn.click()
                        self.page.wait_for_timeout(500)
                        opts = self.get_dropdown_options() if self.page.locator(".ant-modal .ant-select").count() > 0 else []
                        if self.page.locator(".ant-modal").count() > 0 and self.page.locator(".ant-modal").first.is_visible():
                            self.cancel_modal()
                        assert not any(temp in o for o in opts), f"Inactive Line of Treatment '{temp}' appeared downstream!"
            return True
        finally:
            self.cleanup_record(sm, temp, domain="AYURVEDIC")

    def attempt_ayurvedic_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-AYU-UPD-NEG-01: Duplicate & blank validation on Line of Treatment Edit."""
        return self._verify_duplicate_and_blank_update("Line of Treatment", "AYURVEDIC", "QA_AyuUpdDup")

    def attempt_ayurvedic_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-AYU-UPD-NEG-02: Discard unsaved Line of Treatment edit via Cancel / Esc / F5."""
        data = get_acq_update_payload(test_case_id)
        return self._verify_cancel_esc_reload_discard("Line of Treatment", "AYURVEDIC", data["updated_name"] or "Temp_Unsaved_Ayur")

    # ==================== CASE CLOSURE UPDATE ====================

    def update_case_closure_details(self, test_case_id: str) -> bool:
        """TC-CC-UPD-POS-01: Edit Referral Subtype Name & Description preserving ID."""
        data = get_acq_update_payload(test_case_id)
        sm = "Referral Subtype"
        ts = int(time.time()) % 100000
        orig = f"{data['original_name'] or 'CCOrig'}_{ts}"
        upd = f"{data['updated_name'] or 'Cancer Care Center'}_{ts}"
        upd_desc = data["updated_desc"] or "Multidisciplinary tertiary oncology referral"

        self.select_submodule(sm, domain="CASE CLOSURE")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=orig, description="External referral", is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_id = self.locate_row(orig).locator("td").first.inner_text().strip()
            self.click_edit_on_row(target_text=orig, use_search=False)
            self.fill_acq_modal(primary_value=upd, description=upd_desc, is_active=True)
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()

            self.verify_row_details([row_id, upd, upd_desc, "Active"], search_query=upd)
            return True
        finally:
            self.cleanup_record(sm, upd, domain="CASE CLOSURE")
            self.cleanup_record(sm, orig, domain="CASE CLOSURE")

    def deactivate_case_closure_and_verify_downstream(self, test_case_id: str) -> bool:
        """TC-CC-UPD-POS-02: Deactivate Case Closure master & verify Badge / Closure downstream."""
        sm = "Place of Death"
        temp = f"QA_DeactCC_{int(time.time()) % 100000}"
        origin = "/".join(self.page.url.split("/")[:3])
        self.select_submodule(sm, domain="CASE CLOSURE")
        try:
            self.click_add_record()
            self.fill_acq_modal(primary_value=temp, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp)
            self.fill_acq_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp, "Inactive"], search_query=temp)

            self.page.goto(f"{origin}/patients", wait_until="domcontentloaded")
            self.page.wait_for_timeout(1200)
            rac_row = self.page.locator(".ant-table-tbody tr.ant-table-row:has-text('RAC')").first
            if rac_row.count() > 0 and rac_row.is_visible():
                rac_row.click()
                self.page.wait_for_timeout(1200)
                tab = self.page.locator("a:has-text('Closure'), button:has-text('Closure')").first
                if tab.count() > 0 and tab.is_visible():
                    tab.click()
                    self.page.wait_for_timeout(900)
                    close_btn = self.page.locator("main button:has-text('Close Case')").first
                    if close_btn.count() > 0 and close_btn.is_visible():
                        close_btn.click()
                        self.page.wait_for_timeout(500)
                        txt = self.page.locator(".ant-modal").first.inner_text() if self.page.locator(".ant-modal").count() > 0 else ""
                        if self.page.locator(".ant-modal").count() > 0 and self.page.locator(".ant-modal").first.is_visible():
                            self.cancel_modal()
                        assert temp not in txt, f"Inactive Case Closure item '{temp}' appeared in Close Case modal!"
            return True
        finally:
            self.cleanup_record(sm, temp, domain="CASE CLOSURE")

    def attempt_case_closure_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-CC-UPD-NEG-01: Duplicate & blank validation on Place of Death Edit."""
        return self._verify_duplicate_and_blank_update("Place of Death", "CASE CLOSURE", "QA_CCUpdDup")

    def attempt_case_closure_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-CC-UPD-NEG-02: Discard unsaved Case Closure edit via Cancel / Esc / F5."""
        data = get_acq_update_payload(test_case_id)
        return self._verify_cancel_esc_reload_discard(
            "Discontinue : Last Status of Patient in RAC",
            "CASE CLOSURE",
            data["updated_name"] or "Temp_Unsaved_Closure_Edit",
        )

    # ==================== QUESTIONNAIRES UPDATE ====================

    def update_questionnaire_code_mapping_template(self, test_case_id: str) -> bool:
        """TC-QUES-UPD-POS-01: Update Questionnaire Code, Disease Mapping, and Configuration Template."""
        ts = int(time.time()) % 100000
        q_orig, q_upd = f"QA-QO-{ts}", f"QA-QU-{ts}"
        tpl_orig, tpl_upd = f"QA QoL Initial {ts}", f"QA QoL Updated {ts}"

        self.select_submodule("Questionnaire Codes", domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=q_orig, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            row_id = self.locate_row(q_orig).locator("td").first.inner_text().strip()
            self.click_edit_on_row(target_text=q_orig, use_search=False)
            self.fill_acq_modal(code_value=q_upd, is_active=True)
            self.save_modal(via_shortcut=True)
            self.verify_modal_closed_and_toast()
            self.verify_row_details([row_id, q_upd, "Active"], search_query=q_upd)

            # Disease Mapping create & update
            self.select_submodule("Questionnaire Disease Mapping", domain="QUESTIONNAIRES")
            self.click_add_record()
            self.fill_acq_modal(questionnaire_code=q_upd, diseases=["active option"], is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=q_upd)
            selected_upd = self.fill_acq_modal(symptoms=["active option"], is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([q_upd, selected_upd.get("symptom_ids", ""), "Active"], search_query=q_upd)

            # Configuration Template publish & edit
            self.select_submodule("Configuration Templates", domain="QUESTIONNAIRES")
            self.open_questionnaire_designer()
            self.fill_questionnaire_designer_modal(code=q_upd, title=tpl_orig, version="1.0", instructions="Init instr", add_question=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=q_upd)
            self.fill_questionnaire_designer_modal(title=tpl_upd, instructions="Updated QLQ-C30 v3 instructions", add_question=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([q_upd, tpl_upd, "Updated QLQ-C30 v3"], search_query=q_upd)
            return True
        finally:
            self.cleanup_record("Questionnaire Disease Mapping", q_upd, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Disease Mapping", q_orig, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Codes", q_upd, domain="QUESTIONNAIRES")
            self.cleanup_record("Questionnaire Codes", q_orig, domain="QUESTIONNAIRES")

    def deactivate_questionnaire_and_verify_downstream(self, test_case_id: str) -> bool:
        """TC-QUES-UPD-POS-02: Toggle Questionnaire Code Inactive and verify excluded from Mapping & Designer."""
        sm = "Questionnaire Codes"
        temp_q = f"QA-QINACT-{int(time.time()) % 100000}"
        self.select_submodule(sm, domain="QUESTIONNAIRES")
        try:
            self.click_add_record()
            self.fill_acq_modal(code_value=temp_q, is_active=True)
            self.save_modal()
            self.verify_modal_closed_and_toast()

            self.click_edit_on_row(target_text=temp_q)
            self.fill_acq_modal(is_active=False)
            self.save_modal()
            self.verify_modal_closed_and_toast()
            self.verify_row_details([temp_q, "Inactive"], search_query=temp_q)

            self.select_submodule("Questionnaire Disease Mapping", domain="QUESTIONNAIRES")
            self.click_add_record()
            map_opts = self.get_dropdown_options("questionnaire_code_id")
            self.cancel_modal()
            assert not any(temp_q in o for o in map_opts), (
                f"Inactive Questionnaire Code '{temp_q}' appeared in Questionnaire Disease Mapping dropdown!"
            )

            self.select_submodule("Configuration Templates", domain="QUESTIONNAIRES")
            self.open_questionnaire_designer()
            des_opts = self.get_dropdown_options()
            self.cancel_modal()
            assert not any(temp_q in o for o in des_opts), (
                f"Inactive Questionnaire Code '{temp_q}' appeared in Design Questionnaire dropdown!"
            )
            return True
        finally:
            self.cleanup_record(sm, temp_q, domain="QUESTIONNAIRES")

    def attempt_questionnaire_duplicate_and_blank_update(self, test_case_id: str) -> bool:
        """TC-QUES-UPD-NEG-01: Duplicate & blank validation on Questionnaire Codes Edit."""
        return self._verify_duplicate_and_blank_update("Questionnaire Codes", "QUESTIONNAIRES", "QA-QUPDD", is_code=True)

    def attempt_questionnaire_cancel_esc_discard(self, test_case_id: str) -> bool:
        """TC-QUES-UPD-NEG-02: Discard unsaved Configuration Template edit via Cancel / Esc / F5."""
        data = get_acq_update_payload(test_case_id)
        temp_title = data["updated_name"] or "Temp_Unsaved_Ques_Template"
        sm = "Configuration Templates"
        self.select_submodule(sm, domain="QUESTIONNAIRES")
        target_row = self.page.locator(".ant-table-tbody tr.ant-table-row:has(button.btn-action-edit:not([disabled]))").first
        cols = [c.inner_text().strip() for c in target_row.locator("td").all()]
        q_code = cols[0]

        self.click_edit_on_row(target_text=q_code)
        self.fill_questionnaire_designer_modal(title=temp_title, add_question=False)
        self.cancel_modal()
        self.verify_row_details([q_code], search_query=q_code)

        modal = self.click_edit_on_row(target_text=q_code)
        self.fill_questionnaire_designer_modal(title=temp_title, add_question=False)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        if modal.is_visible():
            self.page.reload(wait_until="domcontentloaded")
            self.select_submodule(sm, domain="QUESTIONNAIRES")

        self.search_table(temp_title)
        assert self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{temp_title}')").count() == 0
        self.clear_table_search()
        return True
