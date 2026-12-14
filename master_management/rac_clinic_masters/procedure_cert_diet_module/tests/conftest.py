"""
Pytest fixtures for RAC Clinic Masters - Procedure, Certificates & Diet Module.
Supports both root-level and isolated subfolder test execution.
"""
import sys
from pathlib import Path
import pytest
from playwright.sync_api import Page

_TESTS_DIR = Path(__file__).resolve().parent
_PCD_DIR = _TESTS_DIR.parent
_RAC_DIR = _PCD_DIR.parent
_MM_DIR = _RAC_DIR.parent
_ROOT_DIR = _MM_DIR.parent

for _p in [str(_ROOT_DIR), str(_MM_DIR), str(_RAC_DIR), str(_PCD_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_create_page import (
        RacProcCertDietCreatePage,
    )
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_read_page import (
        RacProcCertDietReadPage,
    )
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_update_page import (
        RacProcCertDietUpdatePage,
    )
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_delete_page import (
        RacProcCertDietDeletePage,
    )
except ImportError:
    from pages.rac_proc_cert_diet_create_page import RacProcCertDietCreatePage
    from pages.rac_proc_cert_diet_read_page import RacProcCertDietReadPage
    from pages.rac_proc_cert_diet_update_page import RacProcCertDietUpdatePage
    from pages.rac_proc_cert_diet_delete_page import RacProcCertDietDeletePage


@pytest.fixture
def pcd_create_page(authenticated_page: Page) -> RacProcCertDietCreatePage:
    cp = RacProcCertDietCreatePage(authenticated_page)
    cp.navigate_to_masters_page()
    return cp


@pytest.fixture
def pcd_read_page(authenticated_page: Page) -> RacProcCertDietReadPage:
    rp = RacProcCertDietReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.fixture
def pcd_update_page(authenticated_page: Page) -> RacProcCertDietUpdatePage:
    up = RacProcCertDietUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.fixture
def pcd_delete_page(authenticated_page: Page) -> RacProcCertDietDeletePage:
    dp = RacProcCertDietDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp
