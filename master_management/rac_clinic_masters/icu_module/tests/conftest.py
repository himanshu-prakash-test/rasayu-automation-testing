"""
Pytest fixtures for RAC Clinic Masters - ICU Module.
Supports both root-level and isolated subfolder test execution.
"""
import sys
from pathlib import Path
import pytest
from playwright.sync_api import Page

_TESTS_DIR = Path(__file__).resolve().parent
_ICU_DIR = _TESTS_DIR.parent
_RAC_DIR = _ICU_DIR.parent
_MM_DIR = _RAC_DIR.parent
_ROOT_DIR = _MM_DIR.parent

for _p in [str(_ROOT_DIR), str(_MM_DIR), str(_RAC_DIR), str(_ICU_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_create_page import RacIcuCreatePage
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_read_page import RacIcuReadPage
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_update_page import RacIcuUpdatePage
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_delete_page import RacIcuDeletePage
except ImportError:
    from pages.rac_icu_create_page import RacIcuCreatePage
    from pages.rac_icu_read_page import RacIcuReadPage
    from pages.rac_icu_update_page import RacIcuUpdatePage
    from pages.rac_icu_delete_page import RacIcuDeletePage


@pytest.fixture
def icu_create_page(authenticated_page: Page) -> RacIcuCreatePage:
    cp = RacIcuCreatePage(authenticated_page)
    cp.navigate_to_masters_page()
    return cp


@pytest.fixture
def icu_read_page(authenticated_page: Page) -> RacIcuReadPage:
    rp = RacIcuReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.fixture
def icu_update_page(authenticated_page: Page) -> RacIcuUpdatePage:
    up = RacIcuUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.fixture
def icu_delete_page(authenticated_page: Page) -> RacIcuDeletePage:
    dp = RacIcuDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp
