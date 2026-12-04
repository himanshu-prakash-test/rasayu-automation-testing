"""
RAC Clinic Masters - ICU Module: CREATE Operation (Negative Test Suite).
Validates TC-NEG-ICU-CREATE-01 through TC-NEG-ICU-CREATE-05 (5 Test Cases).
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
@pytest.mark.negative
class TestRacIcuCreateNeg:
    """Negative Create test suite for RAC Clinic ICU Masters (5 Test Cases)."""

    def test_tc_neg_icu_create_01_empty_mandatory_standard_field(self, icu_create_page: RacIcuCreatePage):
        """TC-NEG-ICU-CREATE-01: Submit Standard Sub-Module with Empty / Whitespace Mandatory Field."""
        icu_create_page.attempt_create_empty_mandatory_standard("TC-NEG-ICU-CREATE-01")

    def test_tc_neg_icu_create_02_missing_ventilator_mode_group(self, icu_create_page: RacIcuCreatePage):
        """TC-NEG-ICU-CREATE-02: Submit Ventilator Mode Without Mandatory Group Dropdown."""
        icu_create_page.attempt_create_missing_parent_dropdown("TC-NEG-ICU-CREATE-02")

    def test_tc_neg_icu_create_03_missing_pr_rr_range_field(self, icu_create_page: RacIcuCreatePage):
        """TC-NEG-ICU-CREATE-03: Submit PR / RR Range with Missing Mandatory Range Field."""
        icu_create_page.attempt_create_missing_range_field("TC-NEG-ICU-CREATE-03")

    def test_tc_neg_icu_create_04_multi_row_missing_mandatory_field(self, icu_create_page: RacIcuCreatePage):
        """TC-NEG-ICU-CREATE-04: Multi-Row Add with One Row Missing Mandatory Field."""
        icu_create_page.attempt_create_multi_row_missing_mandatory("TC-NEG-ICU-CREATE-04")

    def test_tc_neg_icu_create_05_cancel_close_add_modal(self, icu_create_page: RacIcuCreatePage):
        """TC-NEG-ICU-CREATE-05: Cancel / Close Add Record Modal Discards Input."""
        icu_create_page.attempt_cancel_create_modal("TC-NEG-ICU-CREATE-05")
