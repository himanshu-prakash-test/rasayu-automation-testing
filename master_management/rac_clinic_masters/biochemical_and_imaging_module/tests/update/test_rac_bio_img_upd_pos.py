"""
RAC Clinic Masters - Biochemical & Imaging Module: UPDATE Operation (Positive Test Suite).
Validates TC-BIO-UPD-POS-01 and TC-IMG-UPD-POS-01..02 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_bio_img'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_update_page import (
        RacBioImgUpdatePage,
    )
except ImportError:
    from ...pages.rac_bio_img_update_page import RacBioImgUpdatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.bio_img
@pytest.mark.update
@pytest.mark.positive
class TestRacBioImgUpdPos:
    """Positive Update test suite for RAC Biochemical & Imaging Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-UPD-POS-01")
    def test_tc_bio_upd_pos_01_edit_biochemical_report(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-BIO-UPD-POS-01: Edit Biochemical Report Name and Description."""
        bio_img_update_page.update_biochemical_report_name_and_description("TC-BIO-UPD-POS-01")

    @pytest.mark.tc_id("TC-IMG-UPD-POS-01")
    def test_tc_img_upd_pos_01_edit_investigation_subtype(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-IMG-UPD-POS-01: Edit Dependent Investigation Subtype Name and Description."""
        bio_img_update_page.update_imaging_investigation_subtype("TC-IMG-UPD-POS-01")

    @pytest.mark.tc_id("TC-IMG-UPD-POS-02")
    def test_tc_img_upd_pos_02_deactivate_and_verify_downstream_exclusion(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-IMG-UPD-POS-02: Deactivate Active Master Record & Verify Downstream Dropdown Exclusion."""
        bio_img_update_page.deactivate_record_and_verify_downstream_exclusion("TC-IMG-UPD-POS-02")
