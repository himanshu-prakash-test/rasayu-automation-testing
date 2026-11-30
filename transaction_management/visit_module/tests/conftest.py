import pytest
from playwright.sync_api import Page

try:
    from transaction_management.visit_module.pages.visit_common_page import VisitPage
except ImportError:
    from pages.visit_common_page import VisitPage


@pytest.fixture
def visit_page(authenticated_page: Page) -> VisitPage:
    """Provides an initialized VisitPage instance."""
    return VisitPage(authenticated_page)
