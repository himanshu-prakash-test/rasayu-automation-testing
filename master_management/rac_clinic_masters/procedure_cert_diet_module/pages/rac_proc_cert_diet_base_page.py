"""
Base Page Object for RAC Clinic Masters - Procedure, Certificates & Diet Module (/masters).
Supports all 12 sub-modules across PROCEDURE (7), CERTIFICATES (2), and DIET (3):
- Read-only handling for Procedure Name vs editable sub-masters
- Dynamic modal inputs (#name, #template_name, #language, #code, #description,
  div.rich-text-content[contenteditable='true'], .docx upload via input[type='file'],
  #is_active, and scoped single/multi Ant Design selects)
"""
import os
import re
import tempfile
import zipfile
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

logger = get_logger("RacProcCertDietBasePage")


class RacProcCertDietBasePage(MasterBasePage):
    """Shared Base POM for PROCEDURE (7), CERTIFICATES (2), and DIET (3) sub-modules."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.last_selected: Dict[str, str] = {}
        self._temp_files: List[str] = []

    def navigate_to_masters_page(self) -> None:
        """Navigates to /masters and activates RAC clinic."""
        super().navigate_to_masters_page()
        self.ensure_clinic_active("RAC")

    def ensure_clinic_active(self, clinic_name: str = "RAC") -> None:
        """Switches between RAC and DWC clinic toggles cleanly."""
        btn = self.page.locator(
            f"button.master-clinic-picker-btn:has-text('{clinic_name}'), "
            f".mm-sidebar-clinics button:has-text('{clinic_name}'), "
            f".mm-clinic-toggle button:has-text('{clinic_name}')"
        ).first
        expect(btn).to_be_visible(timeout=10000)
        cls = btn.get_attribute("class") or ""
        if "active" not in cls.lower():
            btn.click()
            try:
                self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=8000)
            except Exception:
                pass
            self.page.wait_for_timeout(450)

    def _domain_for_submodule(self, submodule_name: str) -> str:
        low = submodule_name.strip().lower()
        if any(k in low for k in ["certificate"]):
            return "CERTIFICATES"
        if any(k in low for k in ["language", "diet"]):
            return "DIET"
        return "PROCEDURE"

    def _get_domain_group(self, domain: str) -> Locator:
        """Returns exact div.mm-category-group for PROCEDURE, CERTIFICATES, or DIET."""
        # Exact match avoids 'DIET' matching 'DIET & INTAKE' under DWC
        for grp in self.page.locator("div.mm-category-group").all():
            hdr_txt = grp.locator("button.mm-category-heading").first.inner_text().upper()
            first_line = hdr_txt.splitlines()[0].strip()
            if domain.upper() == "DIET" and first_line.startswith("DIET") and "INTAKE" not in first_line:
                return grp
            if domain.upper() in first_line:
                return grp
        return self.page.locator(f"div.mm-category-group:has(button.mm-category-heading:has-text('{domain}'))").first

    def expand_domain_accordion(self, domain: str) -> Locator:
        """Expands PROCEDURE, CERTIFICATES, or DIET accordion cleanly."""
        if "/masters" not in self.page.url:
            self.navigate_to_masters_page()
        grp = self._get_domain_group(domain)
        hdr = grp.locator("button.mm-category-heading").first
        expect(hdr).to_be_visible(timeout=10000)
        if hdr.get_attribute("aria-expanded") == "false":
            hdr.click()
            self.page.wait_for_timeout(300)
        return hdr

    def select_submodule(self, submodule_name: str, clinic_name: str = "RAC", domain: Optional[str] = None) -> None:
        """Selects exact sidebar sub-module under PROCEDURE, CERTIFICATES, or DIET."""
        dom = domain or self._domain_for_submodule(submodule_name)
        logger.info(f"Selecting [{clinic_name}/{dom}] sub-module: '{submodule_name}'")
        if "/masters" not in self.page.url:
            super().navigate_to_masters_page()
        self.ensure_clinic_active(clinic_name)
        self.clear_sidebar_masters_filter()
        self.expand_domain_accordion(dom)

        grp = self._get_domain_group(dom)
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
        if clean.lower() == "procedure type":
            self.select_procedure_type_filter()

    def select_procedure_type_filter(self, parent_name: Optional[str] = None) -> Optional[str]:
        """
        Procedure Type Master displays rows only after selecting a parent Procedure
        in the main toolbar's 'Select Procedure' filter dropdown.
        """
        filter_sb = self.page.locator(
            "main .ant-select:not(.ant-pagination-options-size-changer)"
        ).first
        if filter_sb.count() == 0 or not filter_sb.is_visible():
            return None
        curr = filter_sb.inner_text().strip()
        if parent_name is None and "select procedure" not in curr.lower():
            return curr
        if parent_name and parent_name.lower() in curr.lower():
            return curr
        filter_sb.click()
        self.page.wait_for_timeout(450)
        dd = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        expect(dd).to_be_visible(timeout=5000)
        if parent_name:
            opt = self._scroll_find_option(dd, parent_name)
        else:
            opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
            if opt.count() == 0:
                self.page.wait_for_timeout(1200)
                opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
        if opt.count() == 0:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(150)
            return None
        expect(opt).to_be_visible(timeout=5000)
        picked = opt.inner_text().strip()
        opt.scroll_into_view_if_needed()
        opt.click(force=True)
        self.wait_for_table_ready()
        return picked

    def wait_for_table_ready(self) -> None:
        """Waits for Ant Design table loading indicators and row hydration."""
        self.page.wait_for_timeout(450)
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=10000)
        except Exception:
            pass
        for _ in range(5):
            r = self.page.locator(".ant-table-tbody tr.ant-table-row").first
            if r.count() == 0 or r.inner_text().replace("\t", "").strip():
                break
            self.page.wait_for_timeout(250)

    def clear_sidebar_masters_filter(self) -> None:
        """Clears sidebar Search Masters filter if non-empty."""
        clr = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clr.count() > 0 and clr.is_visible():
            clr.click()
            self.page.wait_for_timeout(200)
        else:
            sb = self.page.locator("input[placeholder*='Search master']").first
            if sb.count() > 0 and sb.is_visible() and sb.input_value():
                sb.fill("")
                self.page.wait_for_timeout(200)

    def has_add_record_button(self) -> bool:
        """Returns True if current sub-module supports '+ Add Record' (e.g. False for read-only Procedure Name)."""
        btn = self.page.locator("main button:has-text('Add Record')").first
        return btn.count() > 0 and btn.is_visible()

    def _create_temp_docx(self, body_text: str) -> str:
        """Builds a lightweight valid .docx file dynamically for Diet Chart Templates upload."""
        fd, path = tempfile.mkstemp(prefix="rasayu_diet_", suffix=".docx")
        os.close(fd)
        safe_txt = (body_text or "Pathya-Apathya Diet Plan").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(
                "[Content_Types].xml",
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/word/document.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                "</Types>",
            )
            z.writestr(
                "_rels/.rels",
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
                'Target="word/document.xml"/></Relationships>',
            )
            z.writestr(
                "word/document.xml",
                f'<?xml version="1.0" encoding="UTF-8"?>'
                f'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                f"<w:body><w:p><w:r><w:t>{safe_txt}</w:t></w:r></w:p></w:body></w:document>",
            )
        self._temp_files.append(path)
        return path

    def cleanup_temp_files(self) -> None:
        """Deletes temporary generated .docx artifacts."""
        for p in list(self._temp_files):
            try:
                if os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass
        self._temp_files.clear()

    def _scroll_find_option(self, dd: Locator, value: str) -> Locator:
        """Scrolls virtualized or paginated-on-scroll Ant Design dropdown lists to find option."""
        safe = value.replace("'", "\\'")
        sel = f".ant-select-item-option:has-text('{safe}'):not(.ant-select-item-option-disabled)"
        opt = dd.locator(sel).first
        if opt.count() > 0:
            return opt
        holder = dd.locator(".ant-select-dropdown-list-holder, .rc-virtual-list-holder").first
        if holder.count() > 0:
            holder.evaluate("el => { el.scrollTop = 0; }")
            self.page.wait_for_timeout(120)
            for _ in range(20):
                opt = dd.locator(sel).first
                if opt.count() > 0:
                    return opt
                info = holder.evaluate(
                    "el => { const prev = el.scrollTop; const prevH = el.scrollHeight; "
                    "el.scrollTop += 220; el.dispatchEvent(new Event('scroll', {bubbles: true})); "
                    "return {atEnd: el.scrollTop === prev, prevH}; }"
                )
                self.page.wait_for_timeout(450 if info["atEnd"] else 140)
                if dd.locator(sel).first.count() > 0:
                    return dd.locator(sel).first
                new_h = holder.evaluate("el => el.scrollHeight")
                if info["atEnd"] and new_h <= info["prevH"]:
                    break
        return dd.locator(sel).first

    def _select_antd_option(
        self,
        modal: Locator,
        input_id: str,
        value: Optional[str],
        is_multi: bool = False,
        allow_fallback: Optional[bool] = None,
    ) -> Optional[str]:
        """Selects or clears an Ant Design Select (including virtualized & multi-select controls)."""
        sb = modal.locator(f".ant-select:has(input#{input_id})").first
        if sb.count() == 0 or not sb.is_visible() or value is None:
            return None

        if allow_fallback is None:
            allow_fallback = value.lower() == "active option"

        if value == "":
            sb.hover()
            self.page.wait_for_timeout(120)
            clr = sb.locator(".ant-select-clear").first
            if clr.count() > 0 and clr.is_visible():
                clr.click()
                self.page.wait_for_timeout(150)
            return None

        sb.click()
        self.page.wait_for_timeout(300)
        dd = self.page.locator(
            f".ant-select-dropdown:not(.ant-select-dropdown-hidden):has([id^='{input_id}_list'])"
        ).last
        if dd.count() == 0:
            dd = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        expect(dd).to_be_visible(timeout=5000)

        if value.lower() == "active option":
            opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
        else:
            search_inp = sb.locator("input").first
            can_type = search_inp.count() > 0 and search_inp.get_attribute("readonly") is None
            if can_type and not is_multi:
                try:
                    search_inp.fill(value)
                    self.page.wait_for_timeout(250)
                except Exception:
                    pass
            opt = self._scroll_find_option(dd, value)
            if opt.count() == 0 and can_type:
                try:
                    search_inp.fill("")
                    self.page.wait_for_timeout(200)
                except Exception:
                    pass
                opt = self._scroll_find_option(dd, value)
            if opt.count() == 0 and allow_fallback:
                opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first

        try:
            expect(opt).to_be_visible(timeout=5000)
            selected_txt = opt.inner_text().strip()
            try:
                opt.scroll_into_view_if_needed()
                self.page.wait_for_timeout(100)
                if is_multi:
                    opt.evaluate("el => el.click()")
                else:
                    opt.click(force=True)
            except Exception:
                self.page.wait_for_timeout(200)
                retry_opt = dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").filter(
                    has_text=selected_txt[:40]
                ).first
                retry_opt.evaluate("el => el.click()")
        except Exception:
            if dd.is_visible():
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(150)
            raise
        self.page.wait_for_timeout(180)
        if is_multi:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(180)
        self.last_selected[input_id] = selected_txt
        return selected_txt

    def get_dropdown_options(self, input_id: str) -> List[str]:
        """Collects all enabled options across paginated/virtualized Ant Design dropdowns."""
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)
        sb = modal.locator(f".ant-select:has(input#{input_id})").first
        expect(sb).to_be_visible(timeout=5000)
        sb.click()
        self.page.wait_for_timeout(300)
        dd = self.page.locator(
            f".ant-select-dropdown:not(.ant-select-dropdown-hidden):has([id^='{input_id}_list'])"
        ).last
        if dd.count() == 0:
            dd = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        seen: List[str] = []
        holder = dd.locator(".ant-select-dropdown-list-holder, .rc-virtual-list-holder").first
        for _ in range(20):
            for o in dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").all():
                txt = (o.get_attribute("title") or o.inner_text()).strip()
                if txt and txt not in seen:
                    seen.append(txt)
            if holder.count() == 0:
                break
            info = holder.evaluate(
                "el => { const prev = el.scrollTop; const prevH = el.scrollHeight; "
                "el.scrollTop += 220; el.dispatchEvent(new Event('scroll', {bubbles: true})); "
                "return {atEnd: el.scrollTop === prev, prevH}; }"
            )
            self.page.wait_for_timeout(450 if info["atEnd"] else 140)
            new_h = holder.evaluate("el => el.scrollHeight")
            if info["atEnd"] and new_h <= info["prevH"]:
                for o in dd.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").all():
                    txt = (o.get_attribute("title") or o.inner_text()).strip()
                    if txt and txt not in seen:
                        seen.append(txt)
                break
        if holder.count() > 0:
            holder.evaluate("el => { el.scrollTop = 0; }")
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(150)
        return seen

    def fill_pcd_modal(
        self,
        primary_value: Optional[str] = None,
        code_value: Optional[str] = None,
        parent_value: Optional[str] = None,
        body_value: Optional[str] = None,
        description: Optional[str] = None,
        is_active: Optional[bool] = True,
        attach_docx: bool = True,
        disease_value: Optional[str] = None,
        dosha_value: Optional[str] = None,
        template_values: Optional[List[str]] = None,
    ) -> Dict[str, str]:
        """
        Dynamically populates Add/Edit modal across Procedure, Certificates, and Diet masters.
        Detects #name, #template_name, #language, #code, #description, div.rich-text-content,
        input[type='file'] (.docx), #is_active, and parent/mapping selects.
        """
        self.last_selected = {}
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        # 1. Parent / mapping selects
        for sid in ["procedure_master_id", "certificate_type_id", "language_master_id"]:
            self._select_antd_option(modal, sid, parent_value)

        self._select_antd_option(modal, "disease_type_master_id", disease_value)
        self._select_antd_option(modal, "dosha_drushti_master_id", dosha_value)
        if template_values is not None:
            if not template_values:
                self._select_antd_option(modal, "diet_chart_template_id", "", is_multi=True)
            else:
                for tv in template_values:
                    self._select_antd_option(modal, "diet_chart_template_id", tv, is_multi=True)

        # 2. Primary input (#name, #template_name, or #language)
        if primary_value is not None:
            for pid in ["name", "template_name", "language"]:
                inp = modal.locator(f"input#{pid}").first
                if inp.count() > 0 and inp.is_visible():
                    inp.fill("")
                    if primary_value != "":
                        inp.fill(primary_value)
                    break

        # 3. Code input (#code) when visible (Joint, Joint Laterality, Certificate Types)
        code_inp = modal.locator("input#code").first
        if code_inp.count() > 0 and code_inp.is_visible():
            resolved_code = code_value
            if resolved_code is None and primary_value:
                resolved_code = re.sub(r"[^A-Za-z0-9]+", "_", primary_value).strip("_").upper()[:24]
            if resolved_code is not None:
                code_inp.fill("")
                if resolved_code != "":
                    code_inp.fill(resolved_code)

        # 4. Rich text editor (Certificate Templates)
        rte = modal.locator("div.rich-text-content[contenteditable='true'], [contenteditable='true']").first
        if rte.count() > 0 and rte.is_visible() and body_value is not None:
            rte.click()
            rte.fill("")
            if body_value != "":
                rte.fill(body_value)

        # 5. Word .docx file upload (Diet Chart Templates)
        file_inp = modal.locator("input[type='file']").first
        if file_inp.count() > 0 and attach_docx and (body_value is None or body_value != ""):
            docx_path = self._create_temp_docx(body_value or primary_value or "Dietary Plan")
            file_inp.set_input_files(docx_path)
            self.page.wait_for_timeout(300)

        # 6. Description textarea (#description)
        desc_ta = modal.locator("textarea#description, textarea.ant-input, textarea").first
        if desc_ta.count() > 0 and desc_ta.is_visible() and description is not None:
            desc_ta.fill("")
            if description != "":
                desc_ta.fill(description)

        # 7. Status toggle switch (#is_active)
        if is_active is not None:
            sw = modal.locator("button#is_active, .ant-switch").first
            if sw.count() > 0 and sw.is_visible():
                curr = sw.get_attribute("aria-checked") == "true"
                if curr != is_active:
                    sw.click()
                    self.page.wait_for_timeout(150)

        return dict(self.last_selected)

    def save_modal(self, via_shortcut: bool = False) -> None:
        """Saves Add/Edit modal via Alt+S shortcut or Create/Update/Save click."""
        if via_shortcut:
            self.save_via_shortcut("Alt+s")
            return
        modal = self.page.locator(".ant-modal").first
        btn = modal.locator(
            "button:has-text('Create'), button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        expect(btn).to_be_visible(timeout=5000)
        btn.click()
        self.page.wait_for_timeout(700)

    def verify_modal_closed_and_toast(self) -> str:
        """Waits for modal detachment; fails loudly if modal stayed open with an error toast."""
        self.page.wait_for_timeout(400)
        toasts = self.page.eval_on_selector_all(
            ".ant-message-notice, .ant-notification-notice, .ant-alert",
            "els => els.map(e => e.innerText.trim())",
        )
        toast_text = " ".join(toasts).strip()
        try:
            self.page.locator(".ant-modal").first.wait_for(state="detached", timeout=8000)
        except Exception:
            errs = self.page.eval_on_selector_all(
                ".ant-message-notice, .ant-notification-notice, .ant-form-item-explain-error",
                "els => els.map(e => e.innerText.trim())",
            )
            msg = " ".join(errs).strip() or toast_text or "Modal remained open after Save"
            raise AssertionError(f"Save submission failed inside modal: '{msg}'")
        self.cleanup_temp_files()
        self.wait_for_table_ready()
        return toast_text

    def verify_validation_blocked(self, close_after: bool = True) -> bool:
        """Asserts modal remains open or error feedback blocks invalid submission."""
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
        assert modal.is_visible() or has_err or any(
            k in toast_text for k in ["already", "exists", "duplicate", "required", "error", "invalid"]
        ), f"Expected validation error to block submission (toast='{toast_text}')"
        if close_after and modal.is_visible():
            self.cancel_modal()
        self.cleanup_temp_files()
        return True

    def search_table(self, query: str) -> None:
        """Types search text into active sub-module table search input."""
        sb = self.page.locator(
            "input[placeholder*='Search']:not([placeholder*='Search masters']):not([placeholder*='Search Masters'])"
        ).first
        expect(sb).to_be_visible(timeout=5000)
        sb.fill("")
        if query:
            sb.fill(query)
        self.page.wait_for_timeout(600)
        self.wait_for_table_ready()

    def clear_table_search(self) -> None:
        """Clears active table search input."""
        self.search_table("")

    def get_table_total_count(self) -> int:
        """Parses footer total entries count."""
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
        """Locates table row optionally filtering by search_table first."""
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
        """Opens Edit modal on matching row."""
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
        """Clicks Delete button on matching row and awaits confirmation popover/dialog."""
        row = self.locate_row(target_text=target_text, use_search=use_search)
        del_btn = row.locator("button:has(.anticon-delete), button.ant-btn-dangerous, [aria-label='delete']").first
        expect(del_btn).to_be_visible(timeout=5000)
        del_btn.click()
        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button), .ant-modal-confirm, .ant-modal:has-text('Delete')"
        ).last
        expect(dialog).to_be_visible(timeout=5000)
        return dialog

    def confirm_delete(self) -> None:
        """Confirms active delete dialog."""
        btn = self.page.locator(
            ".ant-popconfirm button.ant-btn-primary, "
            ".ant-popover button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-dangerous, "
            "button:has-text('Confirm'), button:has-text('Yes'), button:has-text('OK')"
        ).last
        expect(btn).to_be_visible(timeout=5000)
        btn.click()
        self.page.wait_for_timeout(700)
        self.wait_for_table_ready()

    def cancel_delete(self) -> None:
        """Cancels delete prompt."""
        btn = self.page.locator(
            ".ant-popconfirm button:has-text('Cancel'), .ant-popover button:has-text('Cancel'), .ant-modal-confirm button:has-text('Cancel')"
        ).last
        if btn.is_visible():
            btn.click()
        else:
            self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)

    def verify_row_details(
        self,
        expected_texts: List[str],
        search_query: Optional[str] = None,
        use_search: bool = True,
        clear_search_after: bool = True,
    ) -> None:
        """Asserts all expected values appear inside the located row."""
        query = search_query or next((t for t in expected_texts if t and t not in ("Active", "Inactive", "—")), None)
        row = self.locate_row(target_text=query, use_search=use_search)
        row_txt = row.inner_text().strip()
        for expected in expected_texts:
            if expected:
                assert expected in row_txt, f"Expected '{expected}' in row, got: '{row_txt}'"
        if use_search and clear_search_after:
            self.clear_table_search()

    def cleanup_record(self, submodule: str, target_text: str) -> None:
        """Deletes a disposable test record cleanly in teardown without failing."""
        try:
            self.cleanup_temp_files()
            if self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").count() > 0:
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(150)
            modal = self.page.locator(".ant-modal").first
            if modal.count() > 0 and modal.is_visible():
                self.cancel_modal()
            self.select_submodule(submodule)
            self.search_table(target_text)
            row = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_text}')").first
            if row.count() > 0 and row.is_visible():
                self.click_delete_on_row(target_text=target_text, use_search=False)
                self.confirm_delete()
            self.clear_table_search()
        except Exception as exc:
            logger.warning(f"Cleanup skipped for '{target_text}' in '{submodule}': {exc}")
