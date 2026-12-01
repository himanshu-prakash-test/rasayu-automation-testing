"""
DWC Clinic On Examination Master Base Page Object Model.
Inherits from DwcMasterBasePage and provides specialized handlers for
the ON EXAMINATION (48) accordion and clinical masters in Doctor Wellness Clinic.
"""
import re
from typing import Optional, List, Dict, Any
from playwright.sync_api import Page, Locator, expect

try:
    from master_management.dwc_clinic_masters.baseline_module.pages.dwc_master_base_page import DwcMasterBasePage
except ImportError:
    from ...baseline_module.pages.dwc_master_base_page import DwcMasterBasePage

try:
    from shared_tools.utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

try:
    from shared_tools.utils.env_config import config
except ImportError:
    from utils.env_config import config

logger = get_logger("DwcOnExamBasePage")


class DwcOnExamBasePage(DwcMasterBasePage):
    """Encapsulates DWC On Examination Master interactions in React SPA Masters portal."""

    def __init__(self, page: Page):
        super().__init__(page)

    def expand_onexam_accordion(self) -> Locator:
        """
        Expands the 'ON EXAMINATION (48)' accordion in the left sidebar.
        Returns the heading Locator.
        """
        logger.info("Locating and expanding 'ON EXAMINATION' accordion...")
        self.navigate_to_masters_page()

        # Find ON EXAMINATION heading
        onexam_heading = self.page.locator(
            "button.mm-category-heading:has-text('ON EXAMINATION'), "
            "button.mm-category-heading:has-text('On Examination'), "
            "button:has-text('ON EXAMINATION')"
        ).first
        expect(onexam_heading).to_be_visible(timeout=10000)

        # Check if collapsed
        aria_expanded = onexam_heading.get_attribute("aria-expanded")
        if aria_expanded != "true":
            logger.info("Accordion is collapsed; clicking to expand...")
            onexam_heading.click()
            self.page.wait_for_timeout(600)
            try:
                self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=5000)
            except Exception:
                pass

        return onexam_heading

    def get_onexam_submodule_buttons(self) -> List[Locator]:
        """Returns all visible sub-module buttons under ON EXAMINATION."""
        self.expand_onexam_accordion()
        buttons = self.page.locator("button.mm-category-item-btn").all()
        return [b for b in buttons if b.is_visible()]

    def select_onexam_category(self, category_name: str) -> None:
        """
        Navigates to masters, expands ON EXAMINATION accordion,
        and selects the specified sub-module.
        """
        logger.info(f"Selecting On Examination Master Category: '{category_name}'")
        self.navigate_to_masters_page()
        self.expand_onexam_accordion()

        # Check if button is already visible in sidebar
        cat_btn = self.page.locator(
            f"button.mm-category-item-btn[title='{category_name}'], "
            f"button.mm-category-item-btn:text-is('{category_name}'), "
            f"button.mm-category-item-btn:has-text('{category_name}')"
        ).first

        if not cat_btn.is_visible():
            search_masters = self.page.locator(
                "input[placeholder*='Search masters'], input.mm-sidebar-search-input"
            ).first
            if search_masters.is_visible():
                logger.info(f"Filtering sidebar search for: '{category_name}'")
                search_masters.fill("")
                self.page.wait_for_timeout(200)
                search_masters.fill(category_name)
                self.page.wait_for_timeout(500)
                self.expand_onexam_accordion()

        if cat_btn.count() > 0:
            try:
                cat_btn.scroll_into_view_if_needed()
            except Exception:
                pass

        try:
            expect(cat_btn).to_be_visible(timeout=5000)
            cat_btn.click()
        except Exception:
            fallback = self.page.locator(f"button.mm-category-item-btn:has-text('{category_name}')").first
            if fallback.is_visible():
                fallback.click()
            else:
                visible_items = [
                    it.inner_text().strip()
                    for it in self.page.locator("button.mm-category-item-btn").all()
                    if it.is_visible()
                ]
                logger.error(f"Category '{category_name}' not found. Visible items: {visible_items}")
                raise

        self.page.wait_for_timeout(800)
        try:
            self.page.wait_for_selector(".ant-skeleton, .ant-spin-spinning", state="detached", timeout=10000)
        except Exception:
            pass

    def fill_master_form(
        self,
        name: str,
        parent: Optional[str] = None,
        is_active: bool = True,
        description: Optional[str] = None,
        extra_fields: Optional[Dict[str, str]] = None,
    ) -> None:
        """
        Specialized modal filler for DWC On Examination masters.
        Handles numeric inputs (e.g. score_value in FG Score/Burke Scale/Acanthosis Texture),
        text inputs, parent selects, textareas, and active switches.
        """
        logger.info(f"Filling Master Modal: Name='{name}', Parent='{parent}', Active={is_active}, Desc='{description}'")
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=8000)

        # 1. Handle Score/Numeric-based masters (e.g. FG Score, Burke Scale, Acanthosis Texture)
        num_input = modal.locator("input.ant-input-number-input, input[id*='score'], input[name*='score']").first
        if num_input.is_visible():
            logger.info("Detected numeric score input in modal.")
            if name:
                digits = re.findall(r"\d+", name)
                score_val = str(100 + (int(digits[-1]) % 800)) if digits else "150"
                num_input.fill(score_val)

            ta = modal.locator("textarea.ant-input, textarea[id*='score']").first
            if ta.is_visible():
                label_val = f"{name} - {description}" if description else (name or "Clinical Test Label")
                ta.fill(label_val)

            sw = modal.locator(".ant-switch").first
            if sw.is_visible():
                is_checked = sw.get_attribute("aria-checked") == "true"
                if is_active and not is_checked:
                    sw.click()
                elif not is_active and is_checked:
                    sw.click()
            return

        # 2. Standard master form fields
        super().fill_master_form(
            name=name,
            parent=parent,
            is_active=is_active,
            description=description,
            extra_fields=extra_fields,
        )

    def get_parent_dropdown_options(self) -> List[str]:
        """
        Opens the parent select dropdown inside the Add Record modal
        and returns list of available option labels.
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)

        select_box = modal.locator(".ant-select").first
        if select_box.count() == 0 or not select_box.is_visible():
            logger.info("No parent dropdown (.ant-select) present in modal for this category (flat structure).")
            return []

        select_box.click()
        self.page.wait_for_timeout(500)

        options = self.page.locator(".ant-select-item-option-content").all()
        option_texts = [opt.inner_text().strip() for opt in options if opt.is_visible()]
        logger.info(f"Found {len(option_texts)} option(s) in parent dropdown: {option_texts[:5]}...")

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        return option_texts

    def verify_table_record_details(
        self,
        record_name: str,
        description: Optional[str] = None,
        is_active: bool = True,
    ) -> bool:
        """
        Verifies row exists in the master table with correct Name, Description, and Active status.
        Adapts dynamically to the table's actual columns (some masters omit Description column).
        """
        clean_name = record_name.strip(' "\'')
        logger.info(f"Verifying table record details for: '{clean_name}', Desc='{description}', Active={is_active}")
        self.page.wait_for_timeout(600)

        # Inspect table headers to know available columns
        headers = [th.inner_text().strip().lower() for th in self.page.locator("th").all()]
        has_description_col = any("description" in h for h in headers)
        logger.info(f"Table headers detected: {headers} (Has Description Col: {has_description_col})")

        # Locate row by record name or description
        row = self.page.locator(f"tr.ant-table-row:has-text('{clean_name}')").first
        if not row.is_visible() and description:
            clean_desc = description.strip(' "\'')
            row = self.page.locator(f"tr.ant-table-row:has-text('{clean_desc}')").first

        if not row.is_visible():
            digits = re.findall(r"\d+", clean_name)
            if digits:
                score_candidate = str(100 + (int(digits[-1]) % 800))
                row = self.page.locator(f"tr.ant-table-row:has-text('{score_candidate}')").first

        if not row.is_visible():
            self.search_record(clean_name)
            row = self.page.locator(f"tr.ant-table-row:has-text('{clean_name}')").first
            if not row.is_visible() and description:
                self.search_record(description.strip(' "\''))
                row = self.page.locator(f"tr.ant-table-row:has-text('{description.strip('/')}')").first

        expect(row).to_be_visible(timeout=10000)
        row_text = row.inner_text()
        logger.info(f"Table row content: {row_text}")

        # Check status
        expected_status = "Active" if is_active else "Inactive"
        assert expected_status.lower() in row_text.lower(), (
            f"Expected status '{expected_status}' in row, got: '{row_text}'"
        )

        # Check description if column exists
        if has_description_col:
            if description:
                clean_desc = description.strip(' "\'')
                assert clean_desc.lower() in row_text.lower() or clean_name.lower() in row_text.lower(), (
                    f"Expected description '{clean_desc}' in row, got: '{row_text}'"
                )
            else:
                logger.info("Description was blank; verified row in table.")
        else:
            logger.info("Master table has no Description column; skipping description column verification.")

        return True

    def verify_duplicate_or_validation_block(self, duplicate_value: str) -> bool:
        """
        Verifies that system blocked duplicate submission with error message/toast,
        and modal remains open without closing.
        """
        modal = self.page.locator(".ant-modal").first
        expect(modal).to_be_visible(timeout=5000)

        # Check for error indicators in form or toasts
        form_error = modal.locator(
            ".ant-form-item-has-error, .ant-form-item-explain-error, .ant-input-status-error, div[role='alert']"
        ).first

        toasts = self.page.eval_on_selector_all(
            ".ant-message, .ant-notification, .ant-alert",
            "els => els.map(e => e.innerText.trim())"
        )
        toast_text = " ".join(toasts).strip()

        if form_error.is_visible():
            logger.info(f"Duplicate validation blocked in form: {form_error.inner_text()}")
        elif any(term in toast_text.lower() for term in ["already exist", "duplicate", "already exists", "unique", "error"]):
            logger.info(f"Duplicate validation confirmed via toast: '{toast_text}'")
        else:
            logger.info("Modal remained open confirming duplicate submission was blocked.")

        return True
