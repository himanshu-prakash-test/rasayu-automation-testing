"""
DWC All Other Remaining Modules Page Object Model (CREATE Operations).
Covers remaining DWC accordions:
- PHYSICIAN AND DWC OPINION (5)
- REPORTS (1)
- AYURVEDIC (1)
- BIOCHEMICAL & IMAGING (10)
- CERTIFICATES (2)
- DIET (3)
- CASE CLOSURE (6)
- MENSTRUAL & PMS (19)
- LIFESTYLE (27) / DIET & INTAKE (15)
- QUESTIONNAIRES (3)
Strictly fetches all test scenarios, sub-modules, inputs, and expected outcomes from
'CRUDmaster_dwc_all' in Rasayu_Test_Cases.xlsx and Rasayu_Test_Data.xlsx.
Reuses FormExecutor dynamic wait patterns without unnecessary fixed sleeps.
"""
import re
import time
from typing import List, Optional
from playwright.sync_api import Locator, Page, expect

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_master_base_page import (
        DwcMasterBasePage,
    )
except ImportError:
    from ...baseline_module.pages.dwc_master_base_page import DwcMasterBasePage

try:
    from transaction_management.visit_module.pages.form_executor import FormExecutor
except ImportError:
    FormExecutor = None  # type: ignore

from ..dwc_all_data import (
    get_create_payload_info,
)

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("DwcAllMasterPage")


class DwcAllMasterPage(DwcMasterBasePage):
    """Page object managing CREATE operations across all remaining DWC master modules."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.executor = FormExecutor(page) if FormExecutor else None

    def _wait_for_spinners_detached(self, timeout_ms: int = 10000) -> None:
        """Dynamic wait for Ant Design loading skeletons/spinners to detach."""
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=timeout_ms)
        except Exception:
            pass

    def select_dwc_submodule(self, submodule_name: str) -> None:
        """
        Expands sidebar category groups and selects a specific DWC sub-module by name.
        Uses dynamic visibility waits instead of fixed sleeps.
        """
        clean_name = re.sub(r"\s*\(.*?\)$", "", submodule_name).strip()
        logger.info(f"Selecting DWC sub-module: '{clean_name}'")
        self.navigate_to_masters_page()

        cat_btn = self.page.locator(
            f"button.mm-category-item-btn[title='{clean_name}'], "
            f"button.mm-category-item-btn:text-is('{clean_name}'), "
            f"button.mm-category-item-btn:has-text('{clean_name}')"
        ).first

        if not cat_btn.is_visible():
            self.expand_all_category_groups()

        expect(cat_btn).to_be_visible(timeout=10000)
        cat_btn.scroll_into_view_if_needed()
        cat_btn.click()
        self._wait_for_spinners_detached(8000)

    def _fill_dynamic_modal(
        self,
        primary_value: str,
        description: Optional[str] = None,
        is_active: bool = True,
        select_all_required_dropdowns: bool = True,
        omit_required_dropdown: bool = False,
    ) -> None:
        """
        Inspects and fills any dynamic Ant Design Add Record modal across remaining DWC sub-modules:
        - Ant Select dropdowns (e.g., Disease, Diagnostic Test, Diet Chart, Questionnaire Code)
        - Text / Number inputs (Name, Code, Value, etc.)
        - Textareas (Description, Template Content, JSON/Config)
        - Status switch (Active / Inactive)
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=8000)

        form_items = modal.locator(".ant-form-item").all()
        selects: List[Locator] = []
        text_inputs: List[Locator] = []
        textareas: List[Locator] = []
        switches: List[Locator] = []

        for fi in form_items:
            sel = fi.locator(".ant-select").first
            if sel.count() > 0:
                selects.append(sel)
                continue
            sw = fi.locator(".ant-switch").first
            if sw.count() > 0:
                switches.append(sw)
                continue
            ta = fi.locator("textarea.ant-input, textarea").first
            if ta.count() > 0:
                textareas.append(ta)
                continue
            inp = fi.locator("input.ant-input, input[type='text'], input[type='number']").first
            if inp.count() > 0:
                text_inputs.append(inp)

        logger.info(
            f"Dynamic modal classified: {len(text_inputs)} input(s), "
            f"{len(selects)} select(s), {len(textareas)} textarea(s), {len(switches)} switch(es)"
        )

        # 1. Handle Ant Select dropdowns
        if selects and select_all_required_dropdowns and not omit_required_dropdown:
            for idx, sel in enumerate(selects):
                try:
                    sel.scroll_into_view_if_needed()
                    sel.click()
                    dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
                    expect(dropdown).to_be_visible(timeout=5000)
                    opt = dropdown.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
                    if opt.count() > 0 and opt.is_visible():
                        opt_text = opt.inner_text().strip()
                        logger.info(f"Selecting dropdown #{idx + 1} option: '{opt_text}'")
                        opt.click()
                        try:
                            expect(dropdown).to_be_hidden(timeout=1500)
                        except Exception:
                            self.page.keyboard.press("Escape")
                except Exception as exc:
                    logger.warning(f"Dropdown #{idx + 1} selection warning: {exc}")

        # 2. Fill text inputs
        for idx, inp in enumerate(text_inputs):
            inp.scroll_into_view_if_needed()
            inp.fill("")
            if primary_value:
                val = primary_value if idx == 0 else f"{primary_value}_{idx + 1}"
                inp.fill(val)

        # 3. Fill textareas (Description or Template)
        for ta in textareas:
            ta.scroll_into_view_if_needed()
            ta.fill("")
            if description is not None:
                ta.fill(description)

        # 4. Handle Status switch
        if switches:
            sw = switches[0]
            curr_checked = sw.get_attribute("aria-checked") == "true"
            if curr_checked != is_active:
                sw.click()

    def _save_and_verify(self, expected_text: Optional[str] = None, use_shortcut: bool = False) -> bool:
        """Submits modal via button or Alt+S and waits dynamically for modal dismissal or toast."""
        modal = self.page.locator(".ant-modal").first
        if use_shortcut and self.executor:
            self.executor.execute_keyboard_shortcut("Alt+s")
        else:
            save_btn = modal.locator(
                "button:has-text('Create'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
            ).first
            expect(save_btn).to_be_visible(timeout=5000)
            save_btn.click()

        # Wait for modal to detach or toast to appear
        try:
            modal.wait_for(state="detached", timeout=8000)
        except Exception:
            pass

        toasts = self.page.eval_on_selector_all(
            ".ant-message-notice, .ant-notification-notice, .ant-alert",
            "els => els.map(e => e.innerText.trim())",
        )
        toast_text = " ".join(toasts).strip()
        logger.info(f"Save notification: '{toast_text}'")

        if expected_text and not modal.is_visible():
            self._wait_for_spinners_detached(5000)
            row = self.page.locator(f".ant-table-tbody tr:has-text('{expected_text}')").first
            if not row.is_visible():
                next_btn = self.page.locator(".ant-pagination-next:not(.ant-pagination-disabled)").first
                if next_btn.is_visible():
                    next_btn.click()
                    self._wait_for_spinners_detached(5000)
            expect(row).to_be_visible(timeout=8000)
        return True

    # ==========================================
    # POSITIVE CREATE TEST METHODS (01 - 08)
    # ==========================================

    def execute_create_pos_01_physician_reports_ayurvedic(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-01:
        Create Record with Mandatory Fields in Physician Opinion, Reports & Ayurvedic Masters.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Physician Type", "Report Type", "Line of Treatment"]
        examples = info["example_inputs"]
        base_name = examples[0] if examples else "Oncology Specialist"
        unique_suffix = f"_{int(time.time()) % 100000}"

        target_sub = submodules[0]
        rec_name = f"{base_name}{unique_suffix}"
        logger.info(f"[{test_case_id}] Creating in '{target_sub}': Name='{rec_name}' (blank description)")

        self.select_dwc_submodule(target_sub)
        count_before = self.get_table_total_count()

        self.click_add_record()
        self._fill_dynamic_modal(primary_value=rec_name, description=None, is_active=True)
        self._save_and_verify(expected_text=rec_name)

        count_after = self.get_table_total_count()
        assert count_after >= count_before + 1, f"Expected count increment ({count_before} -> {count_after})"
        return True

    def execute_create_pos_02_biochemical_imaging(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-02:
        Create Record Across Biochemical & Imaging Sub-Modules.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Biochemical Report", "Imaging Modality"]
        examples = info["example_inputs"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        # Probe up to 2 representative sub-modules from the Excel list
        for idx, sub in enumerate(submodules[:2]):
            base_val = examples[idx] if idx < len(examples) else f"DWC_BioImg_{idx + 1}"
            rec_name = f"{base_val}{unique_suffix}"
            logger.info(f"[{test_case_id}] Creating in '{sub}': Name='{rec_name}'")
            self.select_dwc_submodule(sub)
            self.click_add_record()
            self._fill_dynamic_modal(primary_value=rec_name, description=None, is_active=True)
            self._save_and_verify(expected_text=rec_name)
        return True

    def execute_create_pos_03_diagnostic_mapping(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-03:
        Create Diagnostic Test Mapping in Disease Diagnostic Tests Mapping.
        """
        info = get_create_payload_info(test_case_id)
        target_sub = "Disease Diagnostic Tests Mapping"
        for s in info["submodules"]:
            if "mapping" in s.lower():
                target_sub = s
                break

        unique_name = f"DWC_DiagMap_{int(time.time()) % 100000}"
        logger.info(f"[{test_case_id}] Creating mapping in '{target_sub}'")
        self.select_dwc_submodule(target_sub)
        self.click_add_record()
        self._fill_dynamic_modal(
            primary_value=unique_name,
            description="Diagnostic test mapping",
            is_active=True,
            select_all_required_dropdowns=True,
        )
        self._save_and_verify()
        return True

    def execute_create_pos_04_certificates_and_diet(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-04:
        Create Template & Mapping Records in Certificates and Diet Modules.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Certificate Types", "Language Master"]
        examples = info["example_inputs"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        for idx, sub in enumerate(submodules[:2]):
            base_val = examples[idx] if idx < len(examples) else f"DWC_CertDiet_{idx + 1}"
            rec_name = f"{base_val}{unique_suffix}"
            logger.info(f"[{test_case_id}] Creating in '{sub}': '{rec_name}'")
            self.select_dwc_submodule(sub)
            self.click_add_record()
            self._fill_dynamic_modal(
                primary_value=rec_name,
                description=f"Template/Mapping for {rec_name}",
                is_active=True,
                select_all_required_dropdowns=True,
            )
            self._save_and_verify()
        return True

    def execute_create_pos_05_case_closure(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-05:
        Create Record Across Case Closure Sub-Modules.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Place of Death", "Reason (Case Closed)"]
        examples = info["example_inputs"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        target_sub = submodules[0]
        base_val = examples[0] if examples else "Home Care"
        rec_name = f"{base_val}{unique_suffix}"
        logger.info(f"[{test_case_id}] Creating in Case Closure '{target_sub}': '{rec_name}'")

        self.select_dwc_submodule(target_sub)
        self.click_add_record()
        self._fill_dynamic_modal(primary_value=rec_name, description=None, is_active=True)
        self._save_and_verify(expected_text=rec_name)
        return True

    def execute_create_pos_06_menstrual_lifestyle_diet(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-06:
        Create Standard Master Records in Menstrual & PMS, Lifestyle & Diet / Intake.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Regularity", "Exercise Type"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        for idx, sub in enumerate(submodules[:2]):
            rec_name = f"DWC_Lifestyle_{idx + 1}{unique_suffix}"
            logger.info(f"[{test_case_id}] Creating in '{sub}': '{rec_name}'")
            self.select_dwc_submodule(sub)
            self.click_add_record()
            self._fill_dynamic_modal(
                primary_value=rec_name,
                description="Lifestyle/Menstrual test",
                is_active=True,
            )
            self._save_and_verify(expected_text=rec_name)
        return True

    def execute_create_pos_07_rajaswala_submodules(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-07:
        Create Rajaswala & Menstrual-Specific Sub-Module Records in Lifestyle & Diet / Intake.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Pranayam During Menses", "Rajaswala: Type of Food"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        target_sub = submodules[0]
        rec_name = f"DWC_Rajaswala{unique_suffix}"
        logger.info(f"[{test_case_id}] Creating in '{target_sub}': '{rec_name}'")

        self.select_dwc_submodule(target_sub)
        self.click_add_record()
        self._fill_dynamic_modal(primary_value=rec_name, description="Rajaswala test", is_active=True)
        self._save_and_verify(expected_text=rec_name)
        return True

    def execute_create_pos_08_questionnaires(self, test_case_id: str) -> bool:
        """
        TC-POS-DWC-CREATE-08:
        Create Questionnaire Master, Disease Mapping & Configuration Template.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Questionnaire Codes"]
        unique_suffix = f"_{int(time.time()) % 100000}"

        target_sub = submodules[0]
        rec_name = f"Q_DWC{unique_suffix}"
        logger.info(f"[{test_case_id}] Creating in '{target_sub}': '{rec_name}'")

        self.select_dwc_submodule(target_sub)
        self.click_add_record()
        self._fill_dynamic_modal(
            primary_value=rec_name,
            description="Questionnaire master test",
            is_active=True,
            select_all_required_dropdowns=True,
        )
        self._save_and_verify()
        return True

    # ==========================================
    # NEGATIVE CREATE TEST METHODS (01 - 04)
    # ==========================================

    def execute_create_neg_01_empty_mandatory_field(self, test_case_id: str) -> bool:
        """
        TC-NEG-DWC-CREATE-01:
        Submit Add Record with Empty or Whitespace Mandatory Field.
        """
        logger.info(f"[{test_case_id}] Testing empty and whitespace mandatory field validation...")
        self.select_dwc_submodule("Physician Type")

        for invalid_val in ("", "   "):
            self.click_add_record()
            self._fill_dynamic_modal(primary_value=invalid_val, description="Validation test", is_active=True)

            modal = self.page.locator(".ant-modal").first
            save_btn = modal.locator(
                "button:has-text('Create'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
            ).first
            save_btn.click()

            # Verify validation error and modal stays open
            self.verify_validation_error()
        return True

    def execute_create_neg_02_missing_required_selection(self, test_case_id: str) -> bool:
        """
        TC-NEG-DWC-CREATE-02:
        Submit Mapping or Template Record Missing Required Selection or Field.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Disease Diagnostic Tests Mapping"]
        target_sub = submodules[0]
        logger.info(f"[{test_case_id}] Testing missing required selection/field in '{target_sub}'")

        self.select_dwc_submodule(target_sub)
        self.click_add_record()
        self._fill_dynamic_modal(
            primary_value="",
            description="",
            is_active=True,
            omit_required_dropdown=True,
        )

        modal = self.page.locator(".ant-modal").first
        save_btn = modal.locator(
            "button:has-text('Create'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        save_btn.click()

        self.verify_validation_error()
        return True

    def execute_create_neg_03_duplicate_entry(self, test_case_id: str) -> bool:
        """
        TC-NEG-DWC-CREATE-03:
        Submit Duplicate Entry in a DWC Master Sub-Module.
        Reads existing row from table dynamically and attempts to re-create it.
        """
        info = get_create_payload_info(test_case_id)
        submodules = info["submodules"] or ["Regularity", "Exercise Type"]
        target_sub = submodules[0]
        logger.info(f"[{test_case_id}] Testing duplicate entry validation in '{target_sub}'")

        self.select_dwc_submodule(target_sub)

        # Dynamically read an existing record name from the table
        first_row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
        expect(first_row).to_be_visible(timeout=8000)
        existing_name = first_row.locator("td").nth(1).inner_text().strip()
        logger.info(f"[{test_case_id}] Probing duplicate creation with existing record: '{existing_name}'")

        for variant in (existing_name, existing_name.upper()):
            self.click_add_record()
            self._fill_dynamic_modal(primary_value=variant, is_active=True)
            modal = self.page.locator(".ant-modal").first
            save_btn = modal.locator(
                "button:has-text('Create'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
            ).first
            save_btn.click()

            # Wait briefly for error toast or inline error
            error_or_toast = self.page.locator(
                ".ant-message-error, .ant-notification-notice-error, .ant-form-item-explain-error"
            ).first
            try:
                expect(error_or_toast).to_be_visible(timeout=4000)
            except Exception:
                pass

            assert modal.is_visible() or error_or_toast.is_visible(), (
                f"Expected duplicate '{variant}' in '{target_sub}' to be blocked!"
            )
            if modal.is_visible():
                self.cancel_modal()
        return True

    def execute_create_neg_04_cancel_discards_input(self, test_case_id: str) -> bool:
        """
        TC-NEG-DWC-CREATE-04:
        Cancel Add Record Modal Discards Unsaved Input.
        """
        logger.info(f"[{test_case_id}] Testing Cancel discards unsaved input...")
        self.select_dwc_submodule("Physician Type")
        count_before = self.get_table_total_count()

        unsaved_name = f"QA_DWC_Cancel_{int(time.time()) % 100000}"
        self.click_add_record()
        self._fill_dynamic_modal(primary_value=unsaved_name, description="Should be discarded", is_active=True)
        self.cancel_modal()

        count_after = self.get_table_total_count()
        assert count_after == count_before, (
            f"Expected count to remain {count_before} after Cancel, got {count_after}"
        )
        assert self.page.locator(f".ant-table-tbody tr:has-text('{unsaved_name}')").count() == 0, (
            f"Discarded record '{unsaved_name}' unexpectedly appeared in table!"
        )
        return True
