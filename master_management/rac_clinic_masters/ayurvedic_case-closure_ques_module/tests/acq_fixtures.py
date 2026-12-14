"""
Pytest fixtures for RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires.
Hosted in a uniquely imported fixture module to avoid 'tests.conftest' collisions
caused by the hyphen in 'ayurvedic_case-closure_ques_module'.
"""
import sys
import types
from pathlib import Path
import pytest
from playwright.sync_api import Page

_TESTS_DIR = Path(__file__).resolve().parent
_MOD_DIR = _TESTS_DIR.parent
_RAC_DIR = _MOD_DIR.parent
_MM_DIR = _RAC_DIR.parent
_ROOT_DIR = _MM_DIR.parent

for _p in [str(_ROOT_DIR), str(_MM_DIR), str(_RAC_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

_PKG_ALIAS = "rac_ayu_cc_ques_pkg"
if _PKG_ALIAS not in sys.modules:
    _pkg = types.ModuleType(_PKG_ALIAS)
    _pkg.__path__ = [str(_MOD_DIR)]
    _pkg.__package__ = _PKG_ALIAS
    sys.modules[_PKG_ALIAS] = _pkg

from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_create_page import RacAyuCcQuesCreatePage  # noqa: E402
from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_read_page import RacAyuCcQuesReadPage  # noqa: E402
from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_update_page import RacAyuCcQuesUpdatePage  # noqa: E402
from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_delete_page import RacAyuCcQuesDeletePage  # noqa: E402


@pytest.fixture(scope="function")
def acq_create_page(authenticated_page: Page) -> RacAyuCcQuesCreatePage:
    """Initializes RacAyuCcQuesCreatePage on an authenticated session."""
    page_obj = RacAyuCcQuesCreatePage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.fixture(scope="function")
def acq_read_page(authenticated_page: Page) -> RacAyuCcQuesReadPage:
    """Initializes RacAyuCcQuesReadPage on an authenticated session."""
    page_obj = RacAyuCcQuesReadPage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.fixture(scope="function")
def acq_update_page(authenticated_page: Page) -> RacAyuCcQuesUpdatePage:
    """Initializes RacAyuCcQuesUpdatePage on an authenticated session."""
    page_obj = RacAyuCcQuesUpdatePage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj


@pytest.fixture(scope="function")
def acq_delete_page(authenticated_page: Page) -> RacAyuCcQuesDeletePage:
    """Initializes RacAyuCcQuesDeletePage on an authenticated session."""
    page_obj = RacAyuCcQuesDeletePage(authenticated_page)
    page_obj.navigate_to_masters_page()
    return page_obj
