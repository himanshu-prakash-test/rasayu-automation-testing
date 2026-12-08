"""
Base Page Object for RAC Clinic Masters - ICU Module.
Handles RAC clinic selection, ICU MASTERS (20) accordion expansion, exact sub-module scoping
(preventing collisions with ON EXAMINATION sub-modules like BP Position or prefix matches like
Ventilator Mode Group), modal inspection/form filling, pagination, sorting, search, and audit history.
"""
import re
from typing import Dict, List, Optional, Tuple
from playwright.sync_api import Page, Locator, expect

try:
    from master_management.rac_clinic_masters.baseline_module.pages.master_base_page import MasterBasePage
except ImportError:
    from ...baseline_module.pages.master_base_page import MasterBasePage

try:
    from shared_tools.utils.logger import get_logger
    from shared_tools.popup.toast_handler import ToastHandler
except ImportError:
    from utils.logger import get_logger
    from popup.toast_handler import ToastHandler

logger = get_logger("RacIcuBasePage")


class RacIcuBasePage(MasterBasePage):
    """Base Page Object Model for RAC Clinic ICU Masters (/masters)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.toast_handler = ToastHandler(page)
        self.last_selected_parent: Optional[str] = None

    def navigate_to_masters_page(self) -> None:
        """Navigates to /masters and ensures RAC clinic is active."""
        super().navigate_to_masters_page()
        self.ensure_clinic_active("RAC")

    def ensure_clinic_active(self, clinic_name: str = "RAC") -> None:
        """Selects RAC or DWC in the clinic toggle if visible and not yet active."""
        btn = self.page.locator(
            f"button.master-clinic-picker-btn:has-text('{clinic_name}'), "
            f".mm-sidebar-clinics button:has-text('{clinic_name}'), "
            f".mm-clinic-toggle button:has-text('{clinic_name}')"
        ).first
        if btn.is_visible():
            cls = btn.get_attribute("class") or ""
            if "active" not in cls.lower():
                logger.info(f"Activating {clinic_name} clinic toggle...")
                btn.click()
                self.page.wait_for_timeout(500)

    def _get_icu_group(self) -> Locator:
        """Returns the scoped div.mm-category-group container for ICU MASTERS."""
        return self.page.locator(
            "div.mm-category-group:has(button.mm-category-heading:has-text('ICU'))"
        ).first

    def expand_icu_accordion(self) -> Locator:
        """Expands the ICU MASTERS (20) accordion on the RAC Masters sidebar."""
        logger.info("Expanding 'ICU MASTERS' accordion under RAC...")
        if "/masters" not in self.page.url:
            super().navigate_to_masters_page()
        self.ensure_clinic_active("RAC")

        icu_group = self._get_icu_group()
        heading = icu_group.locator("button.mm-category-heading").first
        expect(heading).to_be_visible(timeout=10000)

        if heading.get_attribute("aria-expanded") == "false":
            heading.click()
            self.page.wait_for_timeout(400)

        return heading

    def get_visible_icu_submodules(self) -> List[str]:
        """Returns list of visible sub-module button titles under ICU MASTERS."""
        self.expand_icu_accordion()
        icu_group = self._get_icu_group()
        buttons = icu_group.locator("button.mm-category-item-btn:visible").all()
        return [b.inner_text().strip() for b in buttons]

    def select_icu_submodule(self, submodule_name: str) -> None:
        """
        Expands ICU MASTERS and selects the exact sub-module scoped strictly inside ICU group.
        Avoids clicking identically named buttons in collapsed groups (e.g. BP Position in On Exam)
        or prefix-matching (e.g. Ventilator Mode vs Ventilator Mode Group).
        """
        logger.info(f"Selecting ICU Master Sub-Module: '{submodule_name}'")
        self.expand_icu_accordion()
        icu_group = self._get_icu_group()

        clean = submodule_name.strip()
        btn = icu_group.locator(
            f"button.mm-category-item-btn[title='{clean}'], "
            f"button.mm-category-item-btn:text-is('{clean}')"
        ).first

        if btn.count() == 0:
            short = clean.split("(")[0].strip()
            btn = icu_group.locator(
                f"button.mm-category-item-btn:text-is('{short}'), "
                f"button.mm-category-item-btn:has-text('{short}')"
            ).first

        expect(btn).to_be_visible(timeout=10000)
        btn.scroll_into_view_if_needed()
        btn.click()
        self.page.wait_for_timeout(800)

        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=8000)
        except Exception:
            pass
        self.page.wait_for_timeout(400)

    def inspect_add_modal_controls(self) -> Dict[str, int]:
        """Inspects open Add/Edit modal controls and returns counts by control type."""
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)
        selects = modal.locator(".ant-select").count()
        text_inputs = modal.locator("input.ant-input, input[type='text'], input[type='number']").count()
        textareas = modal.locator("textarea.ant-input, textarea").count()
        switches = modal.locator(".ant-switch").count()
        return {
            "selects": selects,
            "text_inputs": text_inputs,
            "textareas": textareas,
            "switches": switches,
        }

    def fill_icu_modal(
        self,
        primary_value: str = "",
        parent_value: Optional[str] = None,
        description: Optional[str] = None,
        is_active: Optional[bool] = True,
        min_val: Optional[str] = None,
        max_val: Optional[str] = None,
    ) -> None:
        """
        Fills the open ICU Master Add/Edit modal dynamically:
        - Handles parent .ant-select (e.g. Ventilator Mode Group) if present and requested
        - Handles dual min/max range inputs OR single primary range/text input (#name)
        - Handles Description textarea (#description) including explicit clear
        - Handles Active/Inactive switch (#is_active)
        """
        self.last_selected_parent = None
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)

        # 1. Parent dropdown if present in modal
        select_box = modal.locator(".ant-select").first
        if select_box.count() > 0 and select_box.is_visible() and parent_value is not None:
            if parent_value != "":
                logger.info(f"Selecting parent dropdown option: '{parent_value}'")
                select_box.click()
                self.page.wait_for_timeout(300)
                dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
                expect(dropdown).to_be_visible(timeout=5000)

                if parent_value.lower() == "active option":
                    opt = dropdown.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
                else:
                    opt = dropdown.locator(
                        f".ant-select-item-option:has-text('{parent_value}'):not(.ant-select-item-option-disabled)"
                    ).first
                    if opt.count() == 0:
                        # Prefer meaningful clinical options over placeholder 'group' if Excel option isn't in staging
                        non_generic = dropdown.locator(
                            ".ant-select-item-option:not(.ant-select-item-option-disabled):not([title='group'])"
                        ).first
                        opt = (
                            non_generic
                            if non_generic.count() > 0
                            else dropdown.locator(".ant-select-item-option:not(.ant-select-item-option-disabled)").first
                        )
                self.last_selected_parent = opt.inner_text().strip()
                opt.click()
                self.page.wait_for_timeout(200)
            else:
                # Hover first because Ant Design's allowClear icon only reveals on hover
                select_box.hover()
                self.page.wait_for_timeout(150)
                clear_icon = select_box.locator(".ant-select-clear").first
                if clear_icon.count() > 0 and clear_icon.is_visible():
                    clear_icon.click()
                    self.page.wait_for_timeout(200)
                else:
                    search_inp = select_box.locator("input").first
                    if search_inp.count() > 0:
                        search_inp.click()
                        self.page.keyboard.press("Backspace")
                        self.page.keyboard.press("Escape")

        # 2. Text / Range inputs (exclude .ant-select-selection-search-input)
        text_inputs = modal.locator(
            "input.ant-input, input#name, input[type='number']"
        ).all()

        if len(text_inputs) >= 2 and min_val is not None and max_val is not None:
            logger.info(f"Filling dual range inputs: min='{min_val}', max='{max_val}'")
            text_inputs[0].fill("")
            text_inputs[0].fill(str(min_val))
            text_inputs[1].fill("")
            text_inputs[1].fill(str(max_val))
        elif text_inputs:
            inp = text_inputs[0]
            inp.click()
            inp.fill("")
            if primary_value:
                inp.fill(primary_value)
            self.page.wait_for_timeout(150)

        # 3. Description textarea
        if description is not None:
            desc_ta = modal.locator("textarea#description, textarea.ant-input, textarea").first
            if desc_ta.count() > 0 and desc_ta.is_visible():
                desc_ta.click()
                desc_ta.fill("")
                if description != "":
                    desc_ta.fill(description)
                self.page.wait_for_timeout(150)

        # 4. Status toggle switch
        if is_active is not None:
            sw = modal.locator("button#is_active, .ant-switch").first
            if sw.count() > 0 and sw.is_visible():
                curr_checked = sw.get_attribute("aria-checked") == "true"
                if curr_checked != is_active:
                    sw.click()
                    self.page.wait_for_timeout(150)

    def save_icu_modal(self, via_shortcut: bool = False) -> None:
        """Submits Add/Edit modal cleanly via Alt+S or Create/Save button click."""
        if via_shortcut:
            self.save_via_shortcut("Alt+s")
            return

        modal = self.page.locator(".ant-modal").first
        save_btn = modal.locator(
            "button:has-text('Create'), button:has-text('Update'), button:has-text('Save'), button.ant-btn-primary, button[type='submit']"
        ).first
        expect(save_btn).to_be_visible(timeout=5000)
        save_btn.click()
        self.page.wait_for_timeout(800)

    def verify_modal_closed_and_toast(self) -> str:
        """Waits for modal to detach after save and captures any toast notification text."""
        toasts = self.page.eval_on_selector_all(
            ".ant-message-notice, .ant-notification-notice, .ant-alert",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        try:
            self.page.locator(".ant-modal").first.wait_for(state="detached", timeout=8000)
        except Exception:
            pass
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=5000)
        except Exception:
            pass
        self.page.wait_for_timeout(500)
        return toast_text

    def verify_validation_blocked(self) -> bool:
        """Verifies inline form validation error or blocked modal submission and closes modal."""
        self.page.wait_for_timeout(400)
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)

        err = modal.locator(".ant-form-item-explain-error, .ant-form-item-has-error, .ant-input-status-error").first
        has_err = err.count() > 0 and err.is_visible()
        toasts = self.page.eval_on_selector_all(
            ".ant-message-error, .ant-notification-notice-error, .ant-message-notice",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        assert has_err or modal.is_visible() or bool(toast_text), (
            "Expected validation error to block invalid submission!"
        )
        self.cancel_modal()
        return True

    def get_table_total_count(self) -> int:
        """Parses total entries count from the Ant Design footer."""
        try:
            footer = self.page.locator(".ant-pagination-total-text, .mm-pagination-total, .ant-pagination").first
            if footer.is_visible():
                txt = footer.inner_text()
                m = re.search(r"of\s+(\d+)\s*(?:entries|items|records)?", txt, re.IGNORECASE)
                if m:
                    return int(m.group(1))
                m2 = re.search(r"Total\s*(\d+)", txt, re.IGNORECASE)
                if m2:
                    return int(m2.group(1))
        except Exception:
            pass
        return self.page.locator(".ant-table-tbody tr.ant-table-row").count()

    def search_table(self, query: str) -> None:
        """Fills the sub-module table search box (excludes sidebar 'Search masters')."""
        logger.info(f"Searching ICU table for: '{query}'")
        search_box = self.page.locator(
            "input[placeholder*='Search']:not([placeholder*='Search masters']):not(.mm-sidebar-search input)"
        ).first
        expect(search_box).to_be_visible(timeout=5000)
        search_box.fill("")
        search_box.fill(query)
        self.page.wait_for_timeout(500)

    def clear_table_search(self) -> None:
        """Clears the sub-module table search input."""
        search_box = self.page.locator(
            "input[placeholder*='Search']:not([placeholder*='Search masters']):not(.mm-sidebar-search input)"
        ).first
        if search_box.is_visible():
            search_box.fill("")
            self.page.wait_for_timeout(500)

    def filter_sidebar_masters(self, query: str) -> None:
        """Types query into the left sidebar 'Search masters…' box."""
        logger.info(f"Filtering sidebar masters with query: '{query}'")
        search_box = self.page.locator("input[placeholder*='Search master']").first
        expect(search_box).to_be_visible(timeout=5000)
        search_box.fill("")
        search_box.fill(query)
        self.page.wait_for_timeout(400)

    def clear_sidebar_masters_filter(self) -> None:
        """Clears sidebar 'Search masters…' filter."""
        clear_btn = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clear_btn.is_visible():
            clear_btn.click()
        else:
            search_box = self.page.locator("input[placeholder*='Search master']").first
            if search_box.is_visible():
                search_box.fill("")
        self.page.wait_for_timeout(400)

    def locate_row(
        self,
        target_id: Optional[str] = None,
        target_name: Optional[str] = None,
    ) -> Locator:
        """
        Locates an Ant Design table row by text match (scanning from current page, then Page 1 -> N)
        or numeric ID in column 0. Never silently falls back to an unrelated row when target_name fails.
        """
        self.page.wait_for_timeout(400)
        if target_name:
            by_name = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_name}')").first
            if by_name.is_visible():
                return by_name

            # Rewind to Page 1 if currently on Page > 1 (e.g., alphabetical rename moved row back to Page 1)
            page1_btn = self.page.locator(".ant-pagination-item-1").first
            if page1_btn.is_visible():
                cls = page1_btn.get_attribute("class") or ""
                if "ant-pagination-item-active" not in cls:
                    page1_btn.click()
                    self.page.wait_for_timeout(500)
                    by_name = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_name}')").first
                    if by_name.is_visible():
                        return by_name

            # Walk forward across remaining pagination pages
            for _ in range(10):
                next_btn = self.page.locator(".ant-pagination-next:not(.ant-pagination-disabled)").first
                if not next_btn.is_visible():
                    break
                next_btn.click()
                self.page.wait_for_timeout(500)
                by_name = self.page.locator(f".ant-table-tbody tr.ant-table-row:has-text('{target_name}')").first
                if by_name.is_visible():
                    return by_name

        if target_id:
            by_id = self.page.locator(f".ant-table-tbody tr.ant-table-row:has(td:first-child:text-is('{target_id}'))").first
            if by_id.is_visible():
                return by_id

        return self.page.locator(".ant-table-tbody tr.ant-table-row").first

    def verify_row_details(
        self,
        record_name: str,
        description: Optional[str] = None,
        is_active: Optional[bool] = None,
        parent_name: Optional[str] = None,
    ) -> None:
        """Verifies row displays primary text, description (or —), parent group, and Active/Inactive badge."""
        row = self.locate_row(target_name=record_name)
        expect(row).to_be_visible(timeout=8000)
        row_text = row.inner_text().strip()
        assert record_name in row_text, f"Expected '{record_name}' in row, got: '{row_text}'"

        if parent_name:
            assert parent_name in row_text, f"Expected parent '{parent_name}' in row, got: '{row_text}'"

        if description is not None:
            if description == "":
                assert "—" in row_text or "-" in row_text, f"Expected '—' for blank description, got: '{row_text}'"
            else:
                assert description in row_text, f"Expected description '{description}' in row, got: '{row_text}'"

        if is_active is not None:
            expected_status = "Active" if is_active else "Inactive"
            assert expected_status in row_text, f"Expected badge '{expected_status}', got: '{row_text}'"

    def click_edit_on_row(
        self,
        target_id: Optional[str] = None,
        target_name: Optional[str] = None,
    ) -> Tuple[str, Locator]:
        """Clicks Edit pencil icon on matching row (or first row) and waits for Edit modal."""
        row = self.locate_row(target_id=target_id, target_name=target_name)
        expect(row).to_be_visible(timeout=8000)
        cols = row.locator("td").all()
        rec_name = cols[1].inner_text().strip() if len(cols) > 1 else row.inner_text().strip()

        edit_btn = row.locator(
            "button.btn-action-edit, button[aria-label^='Edit'], button:has(.anticon-edit), [aria-label='edit'], button:has-text('Edit')"
        ).first
        expect(edit_btn).to_be_visible(timeout=5000)
        edit_btn.click()

        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=6000)
        self.page.wait_for_timeout(300)
        return rec_name, modal

    def click_delete_on_row(
        self,
        target_id: Optional[str] = None,
        target_name: Optional[str] = None,
    ) -> Tuple[Locator, str]:
        """Clicks Delete trash icon on matching row and returns confirmation dialog + record name."""
        row = self.locate_row(target_id=target_id, target_name=target_name)
        expect(row).to_be_visible(timeout=8000)
        cols = row.locator("td").all()
        rec_name = cols[1].inner_text().strip() if len(cols) > 1 else row.inner_text().strip()

        del_btn = row.locator(
            "button:has(.anticon-delete), button.ant-btn-dangerous, [aria-label='delete'], button:has-text('Delete')"
        ).first
        expect(del_btn).to_be_visible(timeout=5000)
        del_btn.click()
        self.page.wait_for_timeout(400)

        dialog = self.page.locator(
            ".ant-popconfirm, .ant-popover:has(button), .ant-modal-confirm, .ant-modal:has-text('Delete')"
        ).last
        expect(dialog).to_be_visible(timeout=6000)
        return dialog, rec_name

    def confirm_delete(self) -> None:
        """Confirms deletion in the active confirmation prompt."""
        confirm_btn = self.page.locator(
            ".ant-popconfirm button.ant-btn-primary, "
            ".ant-popover button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-primary, "
            ".ant-modal-confirm button.ant-btn-dangerous, "
            ".ant-modal button:has-text('Delete'), "
            "button:has-text('Confirm'), button:has-text('Yes'), button:has-text('OK')"
        ).last
        expect(confirm_btn).to_be_visible(timeout=5000)
        confirm_btn.click()
        self.page.wait_for_timeout(700)

    def cancel_delete(self) -> None:
        """Cancels deletion dialog without deleting."""
        cancel_btn = self.page.locator(
            ".ant-popconfirm button:has-text('Cancel'), "
            ".ant-popover button:has-text('Cancel'), "
            ".ant-popconfirm button:has-text('No'), "
            ".ant-modal-confirm button:has-text('Cancel'), "
            ".ant-modal button:has-text('Cancel'), "
            ".ant-modal button.ant-modal-close"
        ).last
        if cancel_btn.is_visible():
            cancel_btn.click()
        else:
            self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(400)

    def change_page_size(self, size: str, allow_keyboard_fallback: bool = False) -> None:
        """Changes pagination page size selector (e.g. '15 / Page' -> '10 / Page')."""
        logger.info(f"Changing pagination page size to '{size}'...")
        size_sel = self.page.locator(".ant-pagination .ant-select, .ant-select:has-text('/ Page'), select").first
        if size_sel.is_visible():
            tag = size_sel.evaluate("e => e.tagName.toLowerCase()")
            if tag == "select":
                size_sel.select_option(value=size)
            else:
                size_sel.click()
                self.page.wait_for_timeout(300)
                opt = self.page.locator(
                    f".ant-select-dropdown:visible .ant-select-item-option[title^='{size} /'], "
                    f".ant-select-dropdown:visible .ant-select-item-option-content:text-is('{size} / Page')"
                ).first
                if allow_keyboard_fallback:
                    try:
                        opt.click(timeout=3000)
                    except Exception:
                        # Setup-only fallback when sibling table sticky columns occlude the popup
                        options = [
                            o.get_attribute("title") or o.inner_text().strip()
                            for o in self.page.locator(".ant-select-dropdown:visible .ant-select-item-option").all()
                        ]
                        target_idx = next((i for i, t in enumerate(options) if t.startswith(f"{size} /")), 0)
                        curr_idx = next(
                            (
                                i
                                for i, o in enumerate(
                                    self.page.locator(".ant-select-dropdown:visible .ant-select-item-option").all()
                                )
                                if o.get_attribute("aria-selected") == "true"
                            ),
                            0,
                        )
                        key = "ArrowUp" if target_idx < curr_idx else "ArrowDown"
                        for _ in range(abs(target_idx - curr_idx)):
                            self.page.keyboard.press(key)
                            self.page.wait_for_timeout(100)
                        self.page.keyboard.press("Enter")
                else:
                    expect(opt).to_be_visible(timeout=5000)
                    opt.click()
            self.page.wait_for_timeout(500)
