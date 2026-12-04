"""
RAC Clinic Masters - ICU Module: UPDATE Operation (Positive Test Suite).
Validates TC-POS-ICU-UPD-01 through TC-POS-ICU-UPD-06 (6 Test Cases).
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
@pytest.mark.positive
class TestRacIcuUpdPos:
    """Positive Update test suite for RAC Clinic ICU Masters (6 Test Cases)."""

    def test_tc_pos_icu_upd_01_edit_modal_prepopulated(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-01: Verify Pre-Populated Edit Modal Fields."""
        icu_update_page.verify_edit_modal_prepopulated("TC-POS-ICU-UPD-01")

    def test_tc_pos_icu_upd_02_edit_ventilator_mode_group_and_mode(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-02: Edit Ventilator Mode Group Dropdown & Mode Name."""
        icu_update_page.update_ventilator_mode_group_and_mode("TC-POS-ICU-UPD-02")

    def test_tc_pos_icu_upd_03_edit_pr_rr_range_record(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-03: Edit PR & RR Range Masters."""
        icu_update_page.update_pr_and_rr_range_record("TC-POS-ICU-UPD-03")

    def test_tc_pos_icu_upd_04_edit_text_clear_description_and_status(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-04: Edit Text, Clear Description to Dash, & Toggle Status."""
        icu_update_page.update_text_clear_description_and_toggle_status("TC-POS-ICU-UPD-04")

    def test_tc_pos_icu_upd_05_edit_modal_keyboard_shortcuts(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-05: Navigate and Save Edit Modal via Keyboard Shortcuts."""
        icu_update_page.update_via_modal_keyboard_shortcuts("TC-POS-ICU-UPD-05")

    def test_tc_pos_icu_upd_06_save_unchanged_edit(self, icu_update_page: RacIcuUpdatePage):
        """TC-POS-ICU-UPD-06: Open Edit Modal and Save Without Changes."""
        icu_update_page.save_unchanged_edit_modal("TC-POS-ICU-UPD-06")
