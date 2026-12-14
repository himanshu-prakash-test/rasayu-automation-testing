"""
Base Page Object for RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires (/masters).
Supports all 10 sub-modules across AYURVEDIC (1), CASE CLOSURE (6), and QUESTIONNAIRES (3):
- Safe sidebar routing (including special ':' and '()' titles and RAC/DWC switching)
- Dynamic standard (#name, #description, #is_active), code (#code), mapping (single + multi AntD selects),
  and Visual Questionnaire Designer modal handling (Basic Info tabs + Questions & Scores + Publish).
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

logger = get_logger("RacAyuCcQuesBasePage")


class RacAyuCcQuesBasePage(MasterBasePage):
    """Shared Base POM for AYURVEDIC (1), CASE CLOSURE (6), and QUESTIONNAIRES (3)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.last_selected: Dict[str, str] = {}

    def navigate_to_masters_page(self) -> None:
        """Navigates to /masters and activates RAC clinic."""
        super().navigate_to_masters_page()
        self.ensure_clinic_active("RAC")

    def ensure_clinic_active(self, clinic_name: str = "RAC") -> None:
        """Switches cleanly between RAC and DWC clinic toggles."""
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
        if any(k in low for k in ("questionnaire", "configuration template")):
            return "QUESTIONNAIRES"
        if any(k in low for k in ("death", "discontinue", "reason", "referral", "restarted")):
            return "CASE CLOSURE"
        return "AYURVEDIC"

    def _get_domain_group(self, domain: str) -> Locator:
        """Returns exact div.mm-category-group for AYURVEDIC, CASE CLOSURE, or QUESTIONNAIRES."""
        target_up = domain.strip().upper()
        for grp in self.page.locator("div.mm-category-group").all():
            hdr_txt = grp.locator("button.mm-category-heading").first.inner_text().upper()
            first_line = hdr_txt.splitlines()[0].strip()
            if target_up in first_line:
                return grp
        return self.page.locator(f"div.mm-category-group:has(button.mm-category-heading:has-text('{domain}'))").first

    def expand_domain_accordion(self, domain: str) -> Locator:
        """Expands AYURVEDIC, CASE CLOSURE, or QUESTIONNAIRES accordion cleanly."""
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
        """Selects sidebar item safely even when title contains ':' or '()' characters."""
        dom = domain or self._domain_for_submodule(submodule_name)
        target = submodule_name.strip()
        if clinic_name.upper() == "DWC" and " in RAC" in target:
            target = target.replace(" in RAC", " in DWC")

        logger.info(f"Selecting [{clinic_name}/{dom}] sub-module: '{target}'")
        if "/masters" not in self.page.url:
            super().navigate_to_masters_page()
        self.ensure_clinic_active(clinic_name)
        self.clear_sidebar_masters_filter()
        self.expand_domain_accordion(dom)

        grp = self._get_domain_group(dom)
        matched_btn: Optional[Locator] = None
        for cand in grp.locator("button.mm-category-item-btn").all():
            title = (cand.get_attribute("title") or "").strip()
            txt = cand.inner_text().strip()
            if title == target or txt == target:
                matched_btn = cand
                break
        if matched_btn is None:
            for cand in grp.locator("button.mm-category-item-btn").all():
                if target.lower() in (cand.get_attribute("title") or cand.inner_text()).lower():
                    matched_btn = cand
                    break

        assert matched_btn is not None, f"Sidebar button '{target}' not found under [{clinic_name}/{dom}]"
        expect(matched_btn).to_be_visible(timeout=10000)
        matched_btn.scroll_into_view_if_needed()
        matched_btn.click()
        self.wait_for_table_ready()

    def wait_for_table_ready(self) -> None:
        """Waits for Ant Design table spinners/skeletons to settle."""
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
        """Clears sidebar Search Masters filter if populated."""
        clr = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clr.count() > 0 and clr.is_visible():
            clr.click()
            self.page.wait_for_timeout(200)
        else:
            sb = self.page.locator("input[placeholder*='Search master']").first
            if sb.count() > 0 and sb.is_visible() and sb.input_value():
                sb.fill("")
                self.page.wait_for_timeout(200)

    def _scroll_find_option(self, dd: Locator, value: str) -> Locator:
        """Scrolls virtualized or infinite-scroll Ant Design dropdowns to locate matching option."""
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
        sb: Locator,
        value: Optional[str],
        input_id: str = "",
        is_multi: bool = False,
        allow_fallback: Optional[bool] = None,
    ) -> Optional[str]:
        """Selects or clears an Ant Design Select control safely across paginated dropdowns."""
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
        dd = (
            self.page.locator(f".ant-select-dropdown:not(.ant-select-dropdown-hidden):has([id^='{input_id}_list'])").last
            if input_id
            else self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        )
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
        if input_id:
            self.last_selected[input_id] = selected_txt
        return selected_txt

    def get_dropdown_options(self, input_id: str = "") -> List[str]:
        """Collects all enabled options across paginated/virtualized Ant Design dropdowns."""
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)
        sb = (
            modal.locator(f".ant-select:has(input#{input_id})").first
            if input_id
            else modal.locator(".ant-select").first
        )
        expect(sb).to_be_visible(timeout=5000)
        sb.click()
        self.page.wait_for_timeout(300)
        dd = (
            self.page.locator(f".ant-select-dropdown:not(.ant-select-dropdown-hidden):has([id^='{input_id}_list'])").last
            if input_id
            else self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
        )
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

    def fill_acq_modal(
        self,
        primary_value: Optional[str] = None,
        code_value: Optional[str] = None,
        description: Optional[str] = None,
        is_active: Optional[bool] = True,
        questionnaire_code: Optional[str] = None,
        diseases: Optional[List[str]] = None,
        symptoms: Optional[List[str]] = None,
    ) -> Dict[str, str]:
        """
        Dynamically populates Add/Edit modal for Line of Treatment, Case Closure (all 6),
        Questionnaire Codes (#code), and Questionnaire Disease Mapping (#questionnaire_code_id,
        #disease_type_ids, #symptom_ids).
        """
        self.last_selected = {}
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        # Mapping dropdowns
        if questionnaire_code is not None:
            sb_qc = modal.locator(".ant-select:has(input#questionnaire_code_id)").first
            self._select_antd_option(modal, sb_qc, questionnaire_code, input_id="questionnaire_code_id")

        if diseases is not None:
            sb_dis = modal.locator(".ant-select:has(input#disease_type_ids)").first
            if not diseases:
                self._select_antd_option(modal, sb_dis, "", input_id="disease_type_ids", is_multi=True)
            else:
                for d in diseases:
                    self._select_antd_option(modal, sb_dis, d, input_id="disease_type_ids", is_multi=True)

        if symptoms is not None:
            sb_sym = modal.locator(".ant-select:has(input#symptom_ids)").first
            if not symptoms:
                self._select_antd_option(modal, sb_sym, "", input_id="symptom_ids", is_multi=True)
            else:
                for s in symptoms:
                    self._select_antd_option(modal, sb_sym, s, input_id="symptom_ids", is_multi=True)

        # Standard #name or Questionnaire Code #code
        name_inp = modal.locator("input#name").first
        if primary_value is not None and name_inp.count() > 0 and name_inp.is_visible():
            name_inp.fill("")
            if primary_value != "":
                name_inp.fill(primary_value)

        code_val = code_value if code_value is not None else primary_value
        code_inp = modal.locator("input#code").first
        if code_val is not None and code_inp.count() > 0 and code_inp.is_visible():
            code_inp.fill("")
            if code_val != "":
                code_inp.fill(code_val)

        # Description textarea (#description)
        desc_ta = modal.locator("textarea#description, textarea.ant-input, textarea").first
        if description is not None and desc_ta.count() > 0 and desc_ta.is_visible():
            desc_ta.fill("")
            if description != "":
                desc_ta.fill(description)

        # Status toggle switch (#is_active)
        if is_active is not None:
            sw = modal.locator("button#is_active, .ant-switch").first
            if sw.count() > 0 and sw.is_visible():
                curr = sw.get_attribute("aria-checked") == "true"
                if curr != is_active:
                    sw.click()
                    self.page.wait_for_timeout(150)

        return dict(self.last_selected)

    def open_questionnaire_designer(self) -> Locator:
        """Opens Visual Questionnaire Designer modal in Configuration Templates."""
        btn = self.page.locator("main button:has-text('Design Questionnaire')").first
        expect(btn).to_be_visible(timeout=8000)
        btn.click()
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)
        self.page.wait_for_timeout(300)
        return modal

    def fill_questionnaire_designer_modal(
        self,
        code: Optional[str] = None,
        title: Optional[str] = None,
        version: Optional[str] = None,
        instructions: Optional[str] = None,
        add_question: bool = True,
    ) -> None:
        """Populates Basic Info & optional Question in Visual Questionnaire Designer modal."""
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        basic_tab = modal.locator("[role='tab']:has-text('Basic Info')").first
        if basic_tab.count() > 0 and basic_tab.is_visible():
            basic_tab.click()
            self.page.wait_for_timeout(200)

        if code is not None and code != "":
            sb = modal.locator(".ant-select").first
            self._select_antd_option(modal, sb, code)

        if title is not None:
            title_inp = modal.locator("input[placeholder*='Hospital'], .ant-form-item:has-text('Full Title') input").first
            if title_inp.count() == 0:
                title_inp = modal.locator("input[type='text']").nth(1)
            expect(title_inp).to_be_visible(timeout=5000)
            title_inp.fill("")
            if title != "":
                title_inp.fill(title)

        if version is not None:
            ver_inp = modal.locator("input[placeholder='1.0'], .ant-form-item:has-text('Version') input").first
            if ver_inp.count() > 0 and ver_inp.is_visible() and not ver_inp.is_disabled():
                ver_inp.fill("")
                if version != "":
                    ver_inp.fill(version)

        if instructions is not None:
            ta = modal.locator("textarea").first
            if ta.count() > 0 and ta.is_visible():
                ta.fill("")
                if instructions != "":
                    ta.fill(instructions)

        if add_question:
            q_tab = modal.locator("[role='tab']:has-text('Questions')").first
            expect(q_tab).to_be_visible(timeout=5000)
            q_tab.click()
            self.page.wait_for_timeout(250)
            tq_btn = modal.locator("button:has-text('Text Question')").first
            expect(tq_btn).to_be_visible(timeout=5000)
            tq_btn.click()
            self.page.wait_for_timeout(300)

    def save_modal(self, via_shortcut: bool = False) -> None:
        """Saves standard modal or Visual Questionnaire Designer modal cleanly."""
        if via_shortcut:
            self.save_via_shortcut("Alt+s")
            return
        modal = self.page.locator(".ant-modal").first
        btn = None
        for sel in [
            "button:has-text('Save & Publish Questionnaire')",
            "button:has-text('Create')",
            "button:has-text('Update')",
            "button:has-text('Save')",
            "button.ant-btn-primary",
        ]:
            cand = modal.locator(sel).first
            if cand.count() > 0 and cand.is_visible():
                btn = cand
                break
        if btn is None:
            btn = modal.locator("button.ant-btn-primary").last
        expect(btn).to_be_visible(timeout=5000)
        btn.click()
        self.page.wait_for_timeout(700)

    def verify_modal_closed_and_toast(self) -> str:
        """Waits for modal detachment and fails with detailed message if blocked."""
        self.page.wait_for_timeout(450)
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
        self.wait_for_table_ready()
        return toast_text

    def verify_validation_blocked(self, close_after: bool = True) -> bool:
        """Asserts modal remains open or validation error blocks invalid submission."""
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
            k in toast_text for k in ["already", "exists", "duplicate", "required", "error", "invalid", "please"]
        ), f"Expected validation error to block submission (toast='{toast_text}')"
        if close_after and modal.is_visible():
            self.cancel_modal()
        return True

    def search_table(self, query: str) -> None:
        """Types search text into active sub-module table search box."""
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
        """Parses footer total entries count (supports Entries and Questionnaires footers)."""
        try:
            footer = self.page.locator(".ant-pagination-total-text, .ant-pagination").first
            if footer.is_visible():
                m = re.search(
                    r"of\s+(\d+)\s*(?:entries|items|records|questionnaires)?",
                    footer.inner_text(),
                    re.IGNORECASE,
                )
                if m:
                    return int(m.group(1))
        except Exception:
            pass
        return self.page.locator(".ant-table-tbody tr.ant-table-row").count()

    def locate_row(self, target_text: Optional[str] = None, use_search: bool = True) -> Locator:
        """Locates table row optionally filtering via search_table first."""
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
        """Opens Edit modal on matching row (standard Edit or Config Template version edit)."""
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
        """Clicks Delete action on matching row and waits for confirmation popover/modal."""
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
        """Confirms active delete confirmation dialog."""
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
        """Cancels delete prompt cleanly."""
        btn = self.page.locator(
            ".ant-popconfirm button:has-text('Cancel'), "
            ".ant-popover button:has-text('Cancel'), "
            ".ant-modal-confirm button:has-text('Cancel')"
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

    def cleanup_record(self, submodule: str, target_text: str, domain: Optional[str] = None) -> None:
        """Deletes a disposable test record cleanly in teardown without masking errors."""
        try:
            if self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").count() > 0:
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(150)
            modal = self.page.locator(".ant-modal").first
            if modal.count() > 0 and modal.is_visible():
                self.cancel_modal()
            self.select_submodule(submodule, domain=domain)
            self.search_table(target_text)
            row = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_text}')").first
            if row.count() > 0 and row.is_visible():
                self.click_delete_on_row(target_text=target_text, use_search=False)
                self.confirm_delete()
            self.clear_table_search()
        except Exception as exc:
            logger.warning(f"Cleanup skipped for '{target_text}' in '{submodule}': {exc}")
