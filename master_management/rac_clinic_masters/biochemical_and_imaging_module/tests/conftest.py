"""
Pytest fixtures for RAC Clinic Masters - Biochemical & Imaging Module.
Supports both root-level and isolated subfolder test execution.
"""
import sys
from pathlib import Path
import pytest
from playwright.sync_api import Page

_TESTS_DIR = Path(__file__).resolve().parent
_BIO_IMG_DIR = _TESTS_DIR.parent
_RAC_DIR = _BIO_IMG_DIR.parent
_MM_DIR = _RAC_DIR.parent
_ROOT_DIR = _MM_DIR.parent

for _p in [str(_ROOT_DIR), str(_MM_DIR), str(_RAC_DIR), str(_BIO_IMG_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_create_page import (
        RacBioImgCreatePage,
    )
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_read_page import (
        RacBioImgReadPage,
    )
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_update_page import (
        RacBioImgUpdatePage,
    )
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_delete_page import (
        RacBioImgDeletePage,
    )
except ImportError:
    from pages.rac_bio_img_create_page import RacBioImgCreatePage
    from pages.rac_bio_img_read_page import RacBioImgReadPage
    from pages.rac_bio_img_update_page import RacBioImgUpdatePage
    from pages.rac_bio_img_delete_page import RacBioImgDeletePage


@pytest.fixture
def bio_img_create_page(authenticated_page: Page) -> RacBioImgCreatePage:
    cp = RacBioImgCreatePage(authenticated_page)
    cp.navigate_to_masters_page()
    return cp


@pytest.fixture
def bio_img_read_page(authenticated_page: Page) -> RacBioImgReadPage:
    rp = RacBioImgReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.fixture
def bio_img_update_page(authenticated_page: Page) -> RacBioImgUpdatePage:
    up = RacBioImgUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.fixture
def bio_img_delete_page(authenticated_page: Page) -> RacBioImgDeletePage:
    dp = RacBioImgDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp
