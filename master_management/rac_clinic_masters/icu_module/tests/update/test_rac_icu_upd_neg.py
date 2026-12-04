"""
RAC Clinic Masters - ICU Module: UPDATE Operation (Negative Test Suite).
Validates TC-NEG-ICU-UPD-01 through TC-NEG-ICU-UPD-04 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_update_page import RacIcuUpdatePage
except ImportError:
    from ...pages.rac_icu_update_page import RacIcuUpdatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.update
@pytest.mark.negative
class TestRacIcuUpdNeg:
    """Negative Update test suite for RAC Clinic ICU Masters (4 Test Cases)."""

    def test_tc_neg_icu_upd_01_clear_mandatory_primary_field(self, icu_update_page: RacIcuUpdatePage):
        """TC-NEG-ICU-UPD-01: Clear Mandatory Primary Field During Edit Blocks Save."""
        icu_update_page.attempt_update_clear_mandatory_primary("TC-NEG-ICU-UPD-01")

    def test_tc_neg_icu_upd_02_clear_mandatory_dropdown_or_range(self, icu_update_page: RacIcuUpdatePage):
        """TC-NEG-ICU-UPD-02: Clear Mandatory Dropdown or Range Field During Edit."""
        icu_update_page.attempt_update_clear_mandatory_dropdown_or_range("TC-NEG-ICU-UPD-02")

    def test_tc_neg_icu_upd_03_cancel_edit_discards_changes(self, icu_update_page: RacIcuUpdatePage):
        """TC-NEG-ICU-UPD-03: Cancel Edit Discards Unsaved UI Modifications."""
        icu_update_page.attempt_cancel_edit_discards_changes("TC-NEG-ICU-UPD-03")

    def test_tc_neg_icu_upd_04_dismiss_edit_via_esc(self, icu_update_page: RacIcuUpdatePage):
        """TC-NEG-ICU-UPD-04: Dismiss Edit Modal via Esc Key Without Saving."""
        icu_update_page.attempt_dismiss_edit_via_esc("TC-NEG-ICU-UPD-04")
