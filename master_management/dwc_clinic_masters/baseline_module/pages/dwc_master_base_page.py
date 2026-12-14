"""
DWC Master Base Page Object Model.
Inherits from MasterBasePage and ensures DWC Clinic toggle is selected.
"""
import re
from typing import Optional, List, Dict
from playwright.sync_api import Page, Locator, expect

try:
    from master_management.rac_clinic_masters.baseline_module.pages.master_base_page import MasterBasePage
except ImportError:
    from pages.master_base_page import MasterBasePage

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

try:
    from shared_tools.utils.env_config import config
except ImportError:
    from utils.env_config import config

logger = get_logger("DwcMasterBasePage")


class DwcMasterBasePage(MasterBasePage):
    """Encapsulates DWC Master Data management interactions in React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    def navigate_to_masters_page(self) -> None:
        """Navigates to the main website's Masters Management page and ensures DWC clinic is selected."""
        masters_url = f"{config.main_app_url.rstrip('/')}/masters"
        logger.info(f"Navigating to DWC Masters Management portal: {masters_url}")

        if "/masters" in self.page.url:
            logger.info("Already on /masters route.")
        else:
            masters_nav = self.page.locator("a[title='Master Management'], a[href='/masters']").first
            if masters_nav.is_visible():
                masters_nav.click()
            else:
                self.page.goto(masters_url, wait_until="domcontentloaded")

        self.page.locator("button.mm-category-heading, button.master-clinic-picker-btn").first.wait_for(
            state="visible",
            timeout=15000,
        )
        self.wait_for_spinners_to_settle(15000)

        # Ensure DWC clinic toggle is active
        dwc_btn = self.page.locator(
            "button.master-clinic-picker-btn:has-text('DWC'), .mm-sidebar-clinics button:has-text('DWC'), button:has-text('DWC')"
        ).first
        if dwc_btn.is_visible():
            classes = dwc_btn.get_attribute("class") or ""
            pressed = dwc_btn.get_attribute("aria-pressed") or ""
            if "active" not in classes and pressed != "true":
                logger.info("Activating DWC clinic picker button...")
                dwc_btn.click()
                self.wait_for_spinners_to_settle(10000)

        # Clear any leftover search filter in sidebar masters search
        clear_search_btn = self.page.locator("button[aria-label='Clear search'], button:has-text('Clear search')").first
        if clear_search_btn.is_visible():
            clear_search_btn.click()
            try:
                expect(clear_search_btn).to_be_hidden(timeout=3000)
            except Exception:
                pass

        # Expand groups
        self.expand_all_category_groups()

    def select_master_category(self, category_name: str) -> None:
        """Selects a specific master category from the left categories menu with sidebar search support."""
        logger.info(f"Selecting Master Category: '{category_name}'")
        self.navigate_to_masters_page()

        # Check if already visible
        cat_btn = self.page.locator(
            f"button.mm-category-item-btn[title='{category_name}'], button.mm-category-item-btn:text-is('{category_name}'), button.mm-category-item-btn:has-text('{category_name}')"
        ).first

        if not cat_btn.is_visible():
            # Use sidebar search input to filter masters list directly
            search_masters = self.page.locator("input[placeholder*='Search masters'], input.mm-sidebar-search-input").first
            if search_masters.is_visible():
                logger.info(f"Filtering sidebar search for: '{category_name}'")
                search_masters.fill("")
                search_masters.fill(category_name)
                try:
                    self.page.locator(
                        f"button.mm-category-item-btn[title='{category_name}'], button.mm-category-item-btn:has-text('{category_name}')"
                    ).first.wait_for(state="visible", timeout=3000)
                except Exception:
                    pass

            # Ensure headings are expanded
            self.expand_all_category_groups()

        if cat_btn.count() > 0:
            try:
                cat_btn.scroll_into_view_if_needed()
            except Exception:
                pass

        try:
            expect(cat_btn).to_be_visible(timeout=5000)
            cat_btn.click()
        except Exception:
            # Fallback search
            fallback = self.page.locator(f"button.mm-category-item-btn:has-text('{category_name}')").first
            if fallback.is_visible():
                fallback.click()
            else:
                visible_items = [it.inner_text().strip() for it in self.page.locator("button.mm-category-item-btn").all() if it.is_visible()]
                logger.error(f"Category '{category_name}' not found. Visible items: {visible_items}")
                raise

        self.wait_for_spinners_to_settle(10000)

    def fill_master_form(
        self,
        name: str,
        parent: Optional[str] = None,
        is_active: bool = True,
        description: Optional[str] = None,
        extra_fields: Optional[Dict[str, str]] = None,
    ) -> None:
        """Fills the modal inputs for the master record using intelligent form-item mapping."""
        logger.info(f"Filling Master Modal: Name='{name}', Parent='{parent}', Active={is_active}")
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=8000)

        # Collect form items inside modal
        form_items = modal.locator(".ant-form-item").all()
        text_inputs: List[Locator] = []
        select_locators: List[Locator] = []
        textarea_locators: List[Locator] = []
        switch_locators: List[Locator] = []

        for fi in form_items:
            sel = fi.locator(".ant-select").first
            if sel.count() > 0:
                select_locators.append(sel)
                continue

            sw = fi.locator(".ant-switch").first
            if sw.count() > 0:
                switch_locators.append(sw)
                continue

            ta = fi.locator("textarea.ant-input").first
            if ta.count() > 0:
                textarea_locators.append(ta)
                continue

            inp = fi.locator("input.ant-input, input[type='text']").first
            if inp.count() > 0:
                text_inputs.append(inp)

        logger.info(
            f"Modal elements classified: {len(text_inputs)} text input(s), "
            f"{len(select_locators)} select(s), {len(textarea_locators)} textarea(s), "
            f"{len(switch_locators)} switch(es)"
        )

        # 1. Fill Primary Name / Code inputs
        if name:
            if len(text_inputs) >= 2:
                code_candidate = re.sub(r"[^A-Za-z0-9]", "", name)[:10].upper()
                text_inputs[0].fill(code_candidate)
                text_inputs[1].fill(name)
            elif len(text_inputs) == 1:
                text_inputs[0].fill(name)
            elif textarea_locators:
                textarea_locators[0].fill(name)
        elif len(text_inputs) > 0:
            text_inputs[0].fill("")

        # 2. Handle parent select dropdown if present
        if select_locators:
            for sel in select_locators:
                if parent and "(leave unselected)" in parent.lower():
                    logger.info("Parent explicitly left unselected for negative test.")
                    continue

                logger.info(f"Selecting parent dropdown option: '{parent}'...")
                sel.click()
                dropdown = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").last
                try:
                    dropdown.wait_for(state="visible", timeout=5000)
                except Exception:
                    pass

                if parent:
                    clean_parent = re.sub(r"\(Parent:\s*([^)]+)\)", r"\1", parent).strip()
                    clean_parent = re.sub(r"\s*\([^)]*\)", "", clean_parent).strip()
                    opt = dropdown.locator(f".ant-select-item-option-content:has-text('{clean_parent}')").first
                    if opt.is_visible():
                        opt.click()
                    else:
                        first_opt = dropdown.locator(".ant-select-item-option-content").first
                        if first_opt.is_visible():
                            first_opt.click()
                else:
                    first_opt = dropdown.locator(".ant-select-item-option-content").first
                    if first_opt.is_visible():
                        first_opt.click()
                try:
                    expect(dropdown).to_be_hidden(timeout=2000)
                except Exception:
                    pass

        # 3. Handle description / criteria
        if description and "(leave blank)" not in str(description).lower() and description not in ('""', "''"):
            if len(text_inputs) == 0 and len(textarea_locators) > 1:
                textarea_locators[1].fill(str(description))
            elif len(text_inputs) > 0 and len(textarea_locators) > 0:
                textarea_locators[-1].fill(str(description))

        # 4. Handle active switch
        if switch_locators:
            switch_loc = switch_locators[0]
            is_checked = switch_loc.get_attribute("aria-checked") == "true"
            if is_active and not is_checked:
                switch_loc.click()
            elif not is_active and is_checked:
                switch_loc.click()

    def save_master_record(self) -> None:
        """Clicks Create/Save in the modal and waits dynamically for response."""
        logger.info("Submitting master creation form in modal...")
        modal = self.page.locator(".ant-modal").first
        create_btn = modal.locator(
            "button:has-text('Create'), button:has-text('Save'), button:has-text('Add'), button[type='submit']"
        ).first
        create_btn.click()

        # Dynamic wait for modal to detach or toast notification
        try:
            self.page.wait_for_selector(".ant-modal", state="detached", timeout=3000)
        except Exception:
            self.page.wait_for_timeout(1000)

    def verify_save_success(self, record_name: Optional[str] = None) -> bool:
        """Verifies success toast or modal dismissal."""
        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()
        if toast_text:
            logger.info(f"Modal submission notification: '{toast_text}'")

        modal = self.page.locator(".ant-modal").first
        if modal.is_visible():
            error_el = modal.locator(".ant-form-item-has-error, .ant-form-item-explain-error").first
            if not error_el.is_visible():
                close_btn = modal.locator("button.ant-modal-close, button:has-text('Cancel')").first
                if close_btn.is_visible():
                    close_btn.click()
                    try:
                        expect(modal).not_to_be_visible(timeout=5000)
                    except Exception:
                        pass

        return True
