"""
RAC Clinic Masters - Biochemical & Imaging Module: CREATE Operation (Negative Test Suite).
Validates TC-BIO-CREATE-NEG-01..02 and TC-IMG-CREATE-NEG-01..03 (5 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_bio_img'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_create_page import (
        RacBioImgCreatePage,
    )
except ImportError:
    from ...pages.rac_bio_img_create_page import RacBioImgCreatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.bio_img
@pytest.mark.create
@pytest.mark.negative
class TestRacBioImgCreateNeg:
    """Negative Create test suite for RAC Biochemical & Imaging Masters (5 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-CREATE-NEG-01")
    def test_tc_bio_create_neg_01_empty_mandatory_biochemical_fields(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-BIO-CREATE-NEG-01: Create Biochemical Records - Mandatory Fields Left Empty."""
        bio_img_create_page.attempt_biochemical_mandatory_empty("TC-BIO-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-IMG-CREATE-NEG-01")
    def test_tc_img_create_neg_01_empty_mandatory_or_parent_imaging(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-NEG-01: Create Imaging Records - Mandatory Fields or Parents Missing."""
        bio_img_create_page.attempt_imaging_mandatory_empty("TC-IMG-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-BIO-CREATE-NEG-02")
    def test_tc_bio_create_neg_02_duplicate_biochemical_report_blocked(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-BIO-CREATE-NEG-02: Duplicate Name Validation (Exact, Case-Insensitive, Whitespace-Padded)."""
        bio_img_create_page.attempt_biochemical_duplicate_blocked("TC-BIO-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-IMG-CREATE-NEG-02")
    def test_tc_img_create_neg_02_duplicate_imaging_record_blocked(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-NEG-02: Duplicate Imaging Record Validation (Case-Insensitive & Whitespace)."""
        bio_img_create_page.attempt_imaging_duplicate_blocked("TC-IMG-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-IMG-CREATE-NEG-03")
    def test_tc_img_create_neg_03_duplicate_disease_mapping_blocked(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-NEG-03: Duplicate Disease-Test Mapping Prevention."""
        bio_img_create_page.attempt_duplicate_disease_mapping_blocked("TC-IMG-CREATE-NEG-03")
