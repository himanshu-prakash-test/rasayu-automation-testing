"""
Pytest fixtures for On Examination transaction module tests.
Provides instantiated and authenticated OnExamListPage and OnExamFormPage fixtures.
"""
import sys
from pathlib import Path
import pytest
from playwright.sync_api import Page

# Ensure project root, transaction_management, and onexam_module are on sys.path
_TESTS_DIR = Path(__file__).resolve().parent
_ONEXAM_DIR = _TESTS_DIR.parent
_TM_DIR = _ONEXAM_DIR.parent
_ROOT_DIR = _TM_DIR.parent

for _p in [str(_ROOT_DIR), str(_TM_DIR), str(_ONEXAM_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from transaction_management.onexam_module.pages.onexam_common_page import OnExamListPage
    from transaction_management.onexam_module.pages.onexam_form_page import OnExamFormPage
except ImportError:
    try:
        from onexam_module.pages.onexam_common_page import OnExamListPage
        from onexam_module.pages.onexam_form_page import OnExamFormPage
    except ImportError:
        from pages.onexam_common_page import OnExamListPage
        from pages.onexam_form_page import OnExamFormPage


@pytest.fixture
def onexam_list_page(authenticated_page: Page) -> OnExamListPage:
    """Fixture returning instantiated OnExamListPage with active authenticated session."""
    return OnExamListPage(authenticated_page)


@pytest.fixture
def onexam_form_page(authenticated_page: Page) -> OnExamFormPage:
    """Fixture returning instantiated OnExamFormPage with active authenticated session."""
    return OnExamFormPage(authenticated_page)
