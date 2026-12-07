"""
DWC All Other Remaining Modules Test Fixtures.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_master_page import DwcAllMasterPage
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_read_page import DwcAllReadPage
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_update_page import DwcAllUpdatePage
    from master_management.dwc_clinic_masters.allother_remaining_module.pages.dwc_all_delete_page import DwcAllDeletePage
except ImportError:
    from ..pages.dwc_all_master_page import DwcAllMasterPage
    from ..pages.dwc_all_read_page import DwcAllReadPage
    from ..pages.dwc_all_update_page import DwcAllUpdatePage
    from ..pages.dwc_all_delete_page import DwcAllDeletePage


@pytest.fixture
def dwc_all_page(authenticated_page: Page) -> DwcAllMasterPage:
    """Provides an authenticated DwcAllMasterPage session on /masters with DWC clinic toggle active."""
    page_obj = DwcAllMasterPage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.fixture
def read_page(authenticated_page: Page) -> DwcAllReadPage:
    """Provides an authenticated DwcAllReadPage session on /masters with DWC clinic toggle active."""
    rp = DwcAllReadPage(authenticated_page)
    rp.navigate_to_masters_page()
    return rp


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcAllUpdatePage:
    """Provides an authenticated DwcAllUpdatePage session on /masters with DWC clinic toggle active."""
    up = DwcAllUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.fixture
def delete_page(authenticated_page: Page) -> DwcAllDeletePage:
    """Provides an authenticated DwcAllDeletePage session on /masters with DWC clinic toggle active."""
    dp = DwcAllDeletePage(authenticated_page)
    dp.navigate_to_masters_page()
    return dp
