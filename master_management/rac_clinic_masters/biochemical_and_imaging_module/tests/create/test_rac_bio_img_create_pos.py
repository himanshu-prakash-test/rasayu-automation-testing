"""
RAC Clinic Masters - Biochemical & Imaging Module: CREATE Operation (Positive Test Suite).
Validates TC-BIO-CREATE-POS-01..02 and TC-IMG-CREATE-POS-01..04 (6 Test Cases).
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
@pytest.mark.positive
class TestRacBioImgCreatePos:
    """Positive Create test suite for RAC Biochemical & Imaging Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-CREATE-POS-01")
    def test_tc_bio_create_pos_01_standalone_biochemical_report(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-BIO-CREATE-POS-01: Create Standalone Biochemical Report (Mandatory + Optional)."""
        bio_img_create_page.create_standalone_biochemical_report("TC-BIO-CREATE-POS-01")

    @pytest.mark.tc_id("TC-BIO-CREATE-POS-02")
    def test_tc_bio_create_pos_02_dependent_biochemical_parameter(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-BIO-CREATE-POS-02: Create Dependent Biochemical Parameter Linked to Parent Report."""
        bio_img_create_page.create_dependent_biochemical_parameter("TC-BIO-CREATE-POS-02")

    @pytest.mark.tc_id("TC-IMG-CREATE-POS-01")
    def test_tc_img_create_pos_01_standalone_imaging_masters(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-POS-01: Create Standalone Imaging Master Records."""
        bio_img_create_page.create_standalone_imaging_masters("TC-IMG-CREATE-POS-01")

    @pytest.mark.tc_id("TC-IMG-CREATE-POS-02")
    def test_tc_img_create_pos_02_dependent_investigation_type(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-POS-02: Create Dependent Investigation Type Linked to Parent Modality."""
        bio_img_create_page.create_dependent_investigation_type("TC-IMG-CREATE-POS-02")

    @pytest.mark.tc_id("TC-IMG-CREATE-POS-03")
    def test_tc_img_create_pos_03_dependent_investigation_subtype(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-POS-03: Create Multi-Level Dependent Investigation Subtype."""
        bio_img_create_page.create_dependent_investigation_subtype("TC-IMG-CREATE-POS-03")

    @pytest.mark.tc_id("TC-IMG-CREATE-POS-04")
    def test_tc_img_create_pos_04_disease_diagnostic_test_mapping(self, bio_img_create_page: RacBioImgCreatePage):
        """TC-IMG-CREATE-POS-04: Map Biochemical and Imaging Tests to Disease."""
        bio_img_create_page.create_disease_diagnostic_test_mapping("TC-IMG-CREATE-POS-04")
