"""
RAC Clinic Masters - ICU Module: CREATE Operation (Positive Test Suite).
Validates TC-POS-ICU-CREATE-01 through TC-POS-ICU-CREATE-07 (7 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_create_page import RacIcuCreatePage
except ImportError:
    from ...pages.rac_icu_create_page import RacIcuCreatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.create
@pytest.mark.positive
class TestRacIcuCreatePos:
    """Positive Create test suite for RAC Clinic ICU Masters (7 Test Cases)."""

    def test_tc_pos_icu_create_01_dynamic_add_forms_all_20_submodules(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-01: Verify Dynamic Add Form Fields Across All 20 Sub-Modules."""
        icu_create_page.verify_dynamic_add_forms_all_20_submodules("TC-POS-ICU-CREATE-01")

    def test_tc_pos_icu_create_02_mandatory_fields_only(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-02: Create Record with Only Mandatory Fields (Standard Sub-Module)."""
        icu_create_page.create_mandatory_only_record("TC-POS-ICU-CREATE-02")

    def test_tc_pos_icu_create_03_ventilator_mode_with_group(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-03: Create Ventilator Mode Record Mapped to Ventilator Mode Group."""
        icu_create_page.create_ventilator_mode_record("TC-POS-ICU-CREATE-03")

    def test_tc_pos_icu_create_04_pr_and_rr_range_records(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-04: Create PR (Pulse Rate Range) and RR (Respiratory Rate Range) Records."""
        icu_create_page.create_pr_and_rr_range_records("TC-POS-ICU-CREATE-04")

    def test_tc_pos_icu_create_05_optional_description_and_inactive_status(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-05: Create Record with Optional Description & Inactive Status."""
        icu_create_page.create_optional_description_inactive_record("TC-POS-ICU-CREATE-05")

    def test_tc_pos_icu_create_06_multi_row_batch_creation(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-06: Multi-Row Batch Creation via Ctrl + Enter & Alt + S."""
        icu_create_page.create_multi_row_batch("TC-POS-ICU-CREATE-06")

    def test_tc_pos_icu_create_07_add_and_remove_second_row(self, icu_create_page: RacIcuCreatePage):
        """TC-POS-ICU-CREATE-07: Add Second Row in Modal and Remove Before Saving."""
        icu_create_page.create_and_remove_added_row("TC-POS-ICU-CREATE-07")
