"""
DWC Clinic On Examination Module Test Fixtures.
Provides Page Object Model fixtures for CREATE, READ, UPDATE, and DELETE test suites.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_create_page import DwcOnExamCreatePage
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_read_page import DwcOnExamReadPage
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_update_page import DwcOnExamUpdatePage
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_delete_page import DwcOnExamDeletePage
except ImportError:
    from ..pages.dwc_onexam_create_page import DwcOnExamCreatePage
    from ..pages.dwc_onexam_read_page import DwcOnExamReadPage
    from ..pages.dwc_onexam_update_page import DwcOnExamUpdatePage
    from ..pages.dwc_onexam_delete_page import DwcOnExamDeletePage


@pytest.fixture
def onexam_create_page(authenticated_page: Page) -> DwcOnExamCreatePage:
    """Provides an authenticated DwcOnExamCreatePage session on /masters."""
    page = DwcOnExamCreatePage(authenticated_page)
    page.navigate_to_masters_page()
    return page


@pytest.fixture
def master_page(onexam_create_page: DwcOnExamCreatePage) -> DwcOnExamCreatePage:
    """Alias fixture for onexam_create_page."""
    return onexam_create_page


@pytest.fixture
def read_page(authenticated_page: Page) -> DwcOnExamReadPage:
    """Provides an authenticated DwcOnExamReadPage session on /masters."""
    page = DwcOnExamReadPage(authenticated_page)
    page.navigate_to_masters_page()
    return page


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcOnExamUpdatePage:
    """Provides an authenticated DwcOnExamUpdatePage session on /masters."""
    page = DwcOnExamUpdatePage(authenticated_page)
    page.navigate_to_masters_page()
    return page


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcOnExamDeletePage:
    """Provides an authenticated DwcOnExamDeletePage session on /masters."""
    page = DwcOnExamDeletePage(authenticated_page)
    page.navigate_to_masters_page()
    return page
