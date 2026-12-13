"""
Base Page Object for RAC Clinic Masters - Biochemical & Imaging Module (/masters).
Handles RAC/DWC clinic selection, BIOCHEMICAL & IMAGING (10) accordion scoping,
dynamic modal form controls (#code, #name, #unit, #frequency, #description, #is_active,
single & multi Ant Design selects), table hydration, pagination, sorting, search, and CRUD actions.
"""
import re
from typing import Dict, List, Optional
from playwright.sync_api import Locator, Page, expect

try:
    from master_management.rac_clinic_masters.baseline_module.pages.master_base_page import MasterBasePage
except ImportError:
    from ...baseline_module.pages.master_base_page import MasterBasePage

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

logger = get_logger("RacBioImgBasePage")


class RacBioImgBasePage(MasterBasePage):
    """Base Page Object Model covering all 10 sub-modules in BIOCHEMICAL & IMAGING."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.last_selected_values: Dict[str, str] = {}

    def navigate_to_masters_page(self) -> None:
        """Navigates to /masters and ensures RAC clinic is active."""
        super().navigate_to_masters_page()
        self.ensure_clinic_active("RAC")

    def ensure_clinic_active(self, clinic_name: str = "RAC") -> None:
        """Ensures RAC or DWC clinic toggle is selected in /masters sidebar."""
        btn = self.page.locator(
            f"button.master-clinic-picker-btn:has-text('{clinic_name}'), "
            f".mm-sidebar-clinics button:has-text('{clinic_name}'), "
            f".mm-clinic-toggle button:has-text('{clinic_name}')"
        ).first
        expect(btn).to_be_visible(timeout=10000)
        cls = btn.get_attribute("class") or ""
        if "active" not in cls.lower():
            logger.info(f"Switching active clinic toggle to '{clinic_name}'...")
            btn.click()
            try:
                self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=8000)
            except Exception:
                pass
            self.page.wait_for_timeout(500)

    def _get_bio_img_group(self) -> Locator:
        """Returns scoped accordion container for BIOCHEMICAL & IMAGING."""
        return self.page.locator(
            "div.mm-category-group:has(button.mm-category-heading:has-text('BIOCHEMICAL'))"
        ).first

    def expand_bio_img_accordion(self) -> Locator:
        """Expands BIOCHEMICAL & IMAGING (10) accordion under the currently active clinic."""
        if "/masters" not in self.page.url:
            self.navigate_to_masters_page()
        grp = self._get_bio_img_group()
        heading = grp.locator("button.mm-category-heading").first
        expect(heading).to_be_visible(timeout=10000)
        if heading.get_attribute("aria-expanded") == "false":
            heading.click()
            self.page.wait_for_timeout(350)
        return heading

    def get_visible_submodules(self) -> List[str]:
        """Returns list of visible sub-module button names inside BIOCHEMICAL & IMAGING."""
        self.expand_bio_img_accordion()
        grp = self._get_bio_img_group()
        return [b.inner_text().strip() for b in grp.locator("button.mm-category-item-btn:visible").all()]

    def select_bio_img_submodule(self, submodule_name: str, clinic_name: str = "RAC") -> None:
        """Selects exact sub-module scoped under BIOCHEMICAL & IMAGING and waits for table hydration."""
        logger.info(f"Selecting [{clinic_name}] BIOCHEMICAL & IMAGING sub-module: '{submodule_name}'")
        if "/masters" not in self.page.url:
            super().navigate_to_masters_page()
        self.ensure_clinic_active(clinic_name)
        self.clear_sidebar_masters_filter()
        self.expand_bio_img_accordion()

        grp = self._get_bio_img_group()
        clean = submodule_name.strip()
        btn = grp.locator(
            f"button.mm-category-item-btn[title='{clean}'], "
            f"button.mm-category-item-btn:text-is('{clean}')"
        ).first
        if btn.count() == 0:
            btn = grp.locator(f"button.mm-category-item-btn:has-text('{clean}')").first

        expect(btn).to_be_visible(timeout=10000)
        btn.scroll_into_view_if_needed()
        btn.click()
        self.wait_for_table_ready()

    def wait_for_table_ready(self) -> None:
        """Waits for Ant Design table spinners and lazy row cell hydration."""
        self.page.wait_for_timeout(450)
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=10000)
        except Exception:
            pass
        # Allow lazy grids (e.g. Biochemical Report Parameter) to populate cell text
        for _ in range(6):
            row = self.page.locator(".ant-table-tbody tr.ant-table-row").first
            if row.count() == 0:
                break
            txt = row.inner_text().replace("\t", "").strip()
            if txt:
                break
            self.page.wait_for_timeout(300)

    def clear_sidebar_masters_filter(self) -> None:
        """Clears left sidebar 'Search masters...' filter if populated."""
        clear_btn = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clear_btn.count() > 0 and clear_btn.is_visible():
            clear_btn.click()
            self.page.wait_for_timeout(250)
        else:
            sb = self.page.locator("input[placeholder*='Search master']").first
            if sb.count() > 0 and sb.is_visible() and sb.input_value():
                sb.fill("")
                self.page.wait_for_timeout(250)

    def _select_antd_option(
        self,
        modal: Locator,
        input_id: str,
        value: Optional[str],
        is_multi: bool = False,
    ) -> Optional[str]:
        """
        Handles Ant Design single or multi-select inside Add/Edit modal by exact input ID.
        Passing value="" clears existing selection; value="active option" picks first active item.
        Returns selected option text (or None if skipped/cleared).
        """
        sb = modal.locator(f".ant-select:has(input#{input_id})").first
        if sb.count() == 0 or not sb.is_visible() or value is None:
            return None

        if value == "":
            sb.hover()
            self.page.wait_for_timeout(120)
            clr = sb.locator(".ant-select-clear").first
            if clr.count() > 0 and clr.is_visible():
                clr.click()
                self.page.wait_for_timeout(150)
            return None

        logger.info(f"Selecting dropdown '#{input_id}' -> '{value}'")
        sb.click()
        self.page.wait_for_timeout(300)
        dd = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        expect(dd).to_be_visible(timeout=5000)

        if value.lower() == "active option":
            opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
        else:
            search_inp = sb.locator("input").first
            if search_inp.count() > 0:
                try:
                    search_inp.fill(value)
                    self.page.wait_for_timeout(250)
                except Exception:
                    pass
            opt = dd.locator(
                f".ant-select-item-option:has-text('{value}'):not(.ant-select-item-option-disabled)"
            ).first
            if opt.count() == 0 or not opt.is_visible():
                # Clear search text and fall back to first active option
                if search_inp.count() > 0:
                    try:
                        search_inp.fill("")
                        self.page.wait_for_timeout(250)
                    except Exception:
                        pass
                opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first

        expect(opt).to_be_visible(timeout=5000)
        selected_txt = opt.inner_text().strip()
        opt.click()
        self.page.wait_for_timeout(180)
        if is_multi:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(150)
        self.last_selected_values[input_id] = selected_txt
        return selected_txt

    def get_dropdown_options(self, input_id: str) -> List[str]:
        """Opens specified modal .ant-select by input_id and returns visible active option labels."""
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)
        sb = modal.locator(f".ant-select:has(input#{input_id})").first
        expect(sb).to_be_visible(timeout=5000)
        sb.click()
        self.page.wait_for_timeout(300)
        opts = [
            o.inner_text().strip()
            for o in self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option").all()
        ]
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(150)
        return opts

    def fill_bio_img_modal(
        self,
        primary_value: Optional[str] = None,
        code_value: Optional[str] = None,
        parent_value: Optional[str] = None,
        value_type: Optional[str] = "Numeric",
        unit_value: Optional[str] = None,
        frequency_value: Optional[str] = None,
        description: Optional[str] = None,
        is_active: Optional[bool] = True,
        disease_value: Optional[str] = None,
        bio_report_value: Optional[str] = None,
        imaging_value: Optional[str] = None,
    ) -> Dict[str, str]:
        """
        Dynamically fills whichever inputs/dropdowns exist inside the open BIOCHEMICAL & IMAGING modal.
        Automatically generates a sanitized unique #code if #code input is visible and code_value is None.
        """
        self.last_selected_values = {}
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        # 1. Parent / hierarchical / mapping selects
        for sel_id in [
            "biochemical_report_master_id",
            "imaging_type_master_id",
            "imaging_investigation_type_master_id",
            "imaging_anatomy_master_id",
        ]:
            self._select_antd_option(modal, sel_id, parent_value)

        # Disease Diagnostic Tests Mapping multi-selects
        self._select_antd_option(modal, "disease_type_id", disease_value)
        self._select_antd_option(modal, "biochemical_report_ids", bio_report_value, is_multi=True)
        self._select_antd_option(modal, "imaging_investigation_ids", imaging_value, is_multi=True)

        # 2. Code input (#code) when visible (Imaging Modality, Anatomy, Laterality, Bio Param)
        code_inp = modal.locator("input#code").first
        if code_inp.count() > 0 and code_inp.is_visible():
            resolved_code = code_value
            if resolved_code is None and primary_value:
                resolved_code = re.sub(r"[^A-Za-z0-9]+", "_", primary_value).strip("_").upper()[:24]
            if resolved_code is not None:
                code_inp.fill("")
                if resolved_code != "":
                    code_inp.fill(resolved_code)

        # 3. Primary name input (#name)
        name_inp = modal.locator("input#name").first
        if name_inp.count() > 0 and name_inp.is_visible() and primary_value is not None:
            name_inp.fill("")
            if primary_value != "":
                name_inp.fill(primary_value)

        # 4. Unit (#unit), Frequency (#frequency), Value Type (#value_type)
        unit_inp = modal.locator("input#unit").first
        if unit_inp.count() > 0 and unit_inp.is_visible() and unit_value is not None:
            unit_inp.fill("")
            if unit_value != "":
                unit_inp.fill(unit_value)

        self._select_antd_option(modal, "value_type", value_type)

        freq_inp = modal.locator("input#frequency").first
        if freq_inp.count() > 0 and freq_inp.is_visible() and frequency_value is not None:
            freq_inp.fill("")
            if frequency_value != "":
                freq_inp.fill(str(frequency_value))

        # 5. Description textarea (#description)
        desc_ta = modal.locator("textarea#description, textarea.ant-input, textarea").first
        if desc_ta.count() > 0 and desc_ta.is_visible() and description is not None:
            desc_ta.fill("")
            if description != "":
                desc_ta.fill(description)

        # 6. Status switch (#is_active)
        if is_active is not None:
            sw = modal.locator("button#is_active, .ant-switch").first
            if sw.count() > 0 and sw.is_visible():
                curr = sw.get_attribute("aria-checked") == "true"
                if curr != is_active:
                    sw.click()
                    self.page.wait_for_timeout(150)

        return dict(self.last_selected_values)

    def save_modal(self, via_shortcut: bool = False) -> None:
        """Submits Add/Edit modal via Alt+S or Create/Update/Save button."""
        if via_shortcut:
            self.save_via_shortcut("Alt+s")
            return
        modal = self.page.locator(".ant-modal").first
        save_btn = modal.locator(
            "button:has-text('Create'), button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        expect(save_btn).to_be_visible(timeout=5000)
        save_btn.click()
        self.page.wait_for_timeout(700)

    def verify_modal_closed_and_toast(self) -> str:
        """Waits for modal detachment; raises explicit error if submission failed with an error toast."""
        self.page.wait_for_timeout(400)
        toasts = self.page.eval_on_selector_all(
            ".ant-message-notice, .ant-notification-notice, .ant-alert",
            "els => els.map(e => e.innerText.trim())",
        )
        toast_text = " ".join(toasts).strip()
        try:
            self.page.locator(".ant-modal").first.wait_for(state="detached", timeout=8000)
        except Exception:
            err_toasts = self.page.eval_on_selector_all(
                ".ant-message-notice, .ant-notification-notice",
                "els => els.map(e => e.innerText.trim())",
            )
            err_msg = " ".join(err_toasts).strip() or toast_text or "Modal remained open after Save click"
            raise AssertionError(f"Record submission failed inside modal: '{err_msg}'")
        self.wait_for_table_ready()
        return toast_text

    def verify_validation_blocked(self, close_after: bool = True) -> bool:
        """Asserts modal stays open or inline/toast error blocks invalid submission."""
        self.page.wait_for_timeout(450)
        modal = self.page.locator(".ant-modal").first
        has_err = modal.locator(
            ".ant-form-item-explain-error, .ant-form-item-has-error, .ant-input-status-error, .ant-select-status-error"
        ).count() > 0
        toasts = self.page.eval_on_selector_all(
            ".ant-message-error, .ant-notification-notice-error, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())",
        )
        toast_text = " ".join(toasts).strip().lower()
        blocked = modal.is_visible() or has_err or any(
            k in toast_text for k in ["already", "exists", "duplicate", "required", "error", "invalid", "please"]
        )
        assert blocked, f"Expected validation error to block submission (toast='{toast_text}')"
        if close_after and modal.is_visible():
            self.cancel_modal()
        return True

    def search_table(self, query: str) -> None:
        """Types search query into sub-module table search input."""
        sb = self.page.locator(
            "input[placeholder*='Search']:not([placeholder*='Search masters']):not(.mm-sidebar-search input)"
        ).first
        expect(sb).to_be_visible(timeout=5000)
        sb.fill("")
        if query:
            sb.fill(query)
        self.page.wait_for_timeout(600)
        self.wait_for_table_ready()

    def clear_table_search(self) -> None:
        """Clears the sub-module table search box."""
        self.search_table("")

    def get_table_total_count(self) -> int:
        """Parses total entries count from Ant Design pagination footer."""
        try:
            footer = self.page.locator(".ant-pagination-total-text, .ant-pagination").first
            if footer.is_visible():
                m = re.search(r"of\s+(\d+)\s*(?:entries|items|records)?", footer.inner_text(), re.IGNORECASE)
                if m:
                    return int(m.group(1))
        except Exception:
            pass
        return self.page.locator(".ant-table-tbody tr.ant-table-row").count()

    def locate_row(self, target_text: Optional[str] = None, use_search: bool = True) -> Locator:
        """Finds matching row (optionally filtering table search first for 160+ entry tables)."""
        if target_text and use_search:
            self.search_table(target_text)
        row = (
            self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_text}')").first
            if target_text
            else self.page.locator(".ant-table-tbody tr.ant-table-row").first
        )
        expect(row).to_be_visible(timeout=8000)
        return row

    def click_edit_on_row(self, target_text: Optional[str] = None, use_search: bool = True) -> Locator:
        """Opens Edit modal on matching row using staging's Lucide Edit button locator."""
        row = self.locate_row(target_text=target_text, use_search=use_search)
        edit_btn = row.locator(
            "button.btn-action-edit, button[aria-label^='Edit'], button:has(.anticon-edit), [aria-label='edit']"
        ).first
        expect(edit_btn).to_be_visible(timeout=5000)
        edit_btn.click()
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)
        self.page.wait_for_timeout(250)
        return modal

    def click_delete_on_row(self, target_text: Optional[str] = None, use_search: bool = True) -> Locator:
        """Clicks red Delete button on matching row and waits for Popconfirm/Modal."""
        row = self.locate_row(target_text=target_text, use_search=use_search)
        del_btn = row.locator(
            "button:has(.anticon-delete), button.ant-btn-dangerous, [aria-label='delete']"
        ).first
        expect(del_btn).to_be_visible(timeout=5000)
        del_btn.click()
        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button), .ant-modal-confirm, .ant-modal:has-text('Delete')"
        ).last
        expect(dialog).to_be_visible(timeout=5000)
        return dialog

    def confirm_delete(self) -> None:
        """Confirms deletion prompt."""
        confirm_btn = self.page.locator(
            ".ant-popconfirm button.ant-btn-primary, "
            ".ant-popover button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-dangerous, "
            "button:has-text('Confirm'), button:has-text('Yes'), button:has-text('OK')"
        ).last
        expect(confirm_btn).to_be_visible(timeout=5000)
        confirm_btn.click()
        self.page.wait_for_timeout(700)
        self.wait_for_table_ready()

    def cancel_delete(self) -> None:
        """Cancels deletion prompt."""
        cancel_btn = self.page.locator(
            ".ant-popconfirm button:has-text('Cancel'), "
            ".ant-popover button:has-text('Cancel'), "
            ".ant-modal-confirm button:has-text('Cancel')"
        ).last
        if cancel_btn.is_visible():
            cancel_btn.click()
        else:
            self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)

    def verify_row_details(
        self,
        expected_texts: List[str],
        use_search: bool = True,
        clear_search_after: bool = True,
        search_query: Optional[str] = None,
    ) -> None:
        """Verifies row exists and contains all expected strings (name, parent, badge, —)."""
        primary = search_query or max(
            (t for t in expected_texts if t and t not in ("Active", "Inactive", "—")),
            key=len,
            default=None,
        )
        row = self.locate_row(target_text=primary, use_search=use_search)
        row_txt = row.inner_text().strip()
        for expected in expected_texts:
            if expected == "":
                continue
            assert expected in row_txt, f"Expected '{expected}' in row text, got: '{row_txt}'"
        if use_search and clear_search_after:
            self.clear_table_search()

    def cleanup_record(self, submodule: str, target_text: str) -> None:
        """Deletes a disposable test record cleanly without failing teardown."""
        try:
            modal = self.page.locator(".ant-modal").first
            if modal.count() > 0 and modal.is_visible():
                self.cancel_modal()
            self.select_bio_img_submodule(submodule)
            self.search_table(target_text)
            row = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_text}')").first
            if row.count() > 0 and row.is_visible():
                self.click_delete_on_row(target_text=target_text, use_search=False)
                self.confirm_delete()
            self.clear_table_search()
        except Exception as exc:
            logger.warning(f"Cleanup skipped for '{target_text}' in '{submodule}': {exc}")
