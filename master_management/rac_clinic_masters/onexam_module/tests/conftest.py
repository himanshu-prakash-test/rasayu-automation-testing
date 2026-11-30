"""
Module-level pytest fixtures for RAC Clinic On Examination Module.
Follows baseline_module/tests/conftest.py conventions.
"""
import pytest
from playwright.sync_api import Page

from ..pages.rac_onexam_create_page import RacOnExamCreatePage
from ..pages.rac_onexam_read_page import RacOnExamReadPage
from ..pages.rac_onexam_update_page import RacOnExamUpdatePage
from ..pages.rac_onexam_delete_page import RacOnExamDeletePage


@pytest.fixture
def create_page(authenticated_page: Page) -> RacOnExamCreatePage:
    """Provides an authenticated RacOnExamCreatePage session on /masters with RAC active."""
    cp = RacOnExamCreatePage(authenticated_page)
    cp.navigate_to_masters_page()
    return cp


@pytest.fixture
def onexam_create_page(create_page: RacOnExamCreatePage) -> RacOnExamCreatePage:
    """Alias for create_page fixture."""
    return create_page


@pytest.fixture
def read_page(authenticated_page: Page) -> RacOnExamReadPage:
    """Provides an authenticated RacOnExamReadPage session on /masters with RAC active."""
    rp = RacOnExamReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.fixture
def update_page(authenticated_page: Page) -> RacOnExamUpdatePage:
    """Provides an authenticated RacOnExamUpdatePage session on /masters with RAC active."""
    up = RacOnExamUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.fixture
def delete_page(authenticated_page: Page) -> RacOnExamDeletePage:
    """Provides an authenticated RacOnExamDeletePage session on /masters with RAC active."""
    dp = RacOnExamDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp
