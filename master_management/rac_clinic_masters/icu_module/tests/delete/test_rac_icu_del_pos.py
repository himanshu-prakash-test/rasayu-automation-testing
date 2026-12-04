"""
RAC Clinic Masters - ICU Module: DELETE Operation (Positive Test Suite).
Validates TC-POS-ICU-DEL-01 through TC-POS-ICU-DEL-03 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_delete_page import RacIcuDeletePage
except ImportError:
    from ...pages.rac_icu_delete_page import RacIcuDeletePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.delete
@pytest.mark.positive
class TestRacIcuDelPos:
    """Positive Delete test suite for RAC Clinic ICU Masters (3 Test Cases)."""

    def test_tc_pos_icu_del_01_open_delete_confirmation_prompt(self, icu_delete_page: RacIcuDeletePage):
        """TC-POS-ICU-DEL-01: Click Delete Icon to Open Confirmation Prompt."""
        icu_delete_page.verify_open_delete_confirmation_prompt("TC-POS-ICU-DEL-01")

    def test_tc_pos_icu_del_02_confirm_record_deletion(self, icu_delete_page: RacIcuDeletePage):
        """TC-POS-ICU-DEL-02: Confirm Deletion and Verify Row Removal & Count Decrement."""
        icu_delete_page.execute_confirm_record_deletion("TC-POS-ICU-DEL-02")

    def test_tc_pos_icu_del_03_delete_while_search_active(self, icu_delete_page: RacIcuDeletePage):
        """TC-POS-ICU-DEL-03: Delete Filtered Record While Search Active and Clear Search."""
        icu_delete_page.execute_delete_while_search_active("TC-POS-ICU-DEL-03")
