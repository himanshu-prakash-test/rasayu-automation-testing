"""
Master Management Automation Test Suite: DWC Clinic - On Examination Module (UPDATE Positive Operations).
Validates TC-UPD-POS-ONEXAM-DWC-01 to TC-UPD-POS-ONEXAM-DWC-03 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster_dwc_on_examination' sheet.
"""
import pytest
from playwright.sync_api import Page

try:
    from master_management.dwc_clinic_masters.onexam_module.pages.dwc_onexam_update_page import DwcOnExamUpdatePage
except ImportError:
    from ...pages.dwc_onexam_update_page import DwcOnExamUpdatePage


@pytest.fixture
def update_page(authenticated_page: Page) -> DwcOnExamUpdatePage:
    """Provides an authenticated DwcOnExamUpdatePage session on /masters."""
    up = DwcOnExamUpdatePage(authenticated_page)
    up.navigate_to_masters_page()
    return up


@pytest.mark.master
@pytest.mark.dwc
@pytest.mark.update
@pytest.mark.positive
@pytest.mark.onexam
class TestDwcOnExamUpdPos:
    """Master Management test suite for DWC Clinic Update On Examination (3 Positive Test Cases)."""

    def test_tc_upd_pos_onexam_dwc_01_clinical_groups_update(self, update_page: DwcOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-DWC-01: Update Records across Vitals, Ashtavidha, Dermatology/Acanthosis, Breast & Pelvic Masters."""
        update_page.execute_clinical_groups_update("TC-UPD-POS-ONEXAM-DWC-01")

    def test_tc_upd_pos_onexam_dwc_02_dependent_child_update(self, update_page: DwcOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-DWC-02: Update Parent Mapping & Finding/Parameter Name on Dependent DWC On Examination Masters."""
        update_page.execute_dependent_child_update("TC-UPD-POS-ONEXAM-DWC-02")

    def test_tc_upd_pos_onexam_dwc_03_inactive_parent_filtering_on_edit(self, update_page: DwcOnExamUpdatePage):
        """TC-UPD-POS-ONEXAM-DWC-03: Verify Inactive Parent Records are Excluded from Edit Dropdown on DWC Dependent Masters."""
        update_page.verify_inactive_parent_excluded_from_edit("TC-UPD-POS-ONEXAM-DWC-03")
