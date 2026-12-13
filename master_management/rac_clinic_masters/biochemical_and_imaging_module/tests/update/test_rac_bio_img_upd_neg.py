"""
RAC Clinic Masters - Biochemical & Imaging Module: UPDATE Operation (Negative Test Suite).
Validates TC-BIO-UPD-NEG-01 and TC-IMG-UPD-NEG-01..02 (3 Test Cases).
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
@pytest.mark.negative
class TestRacBioImgUpdNeg:
    """Negative Update test suite for RAC Biochemical & Imaging Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-UPD-NEG-01")
    def test_tc_bio_upd_neg_01_duplicate_biochemical_update_blocked(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-BIO-UPD-NEG-01: Update Biochemical Report to Duplicate Existing Name."""
        bio_img_update_page.attempt_biochemical_duplicate_update_blocked("TC-BIO-UPD-NEG-01")

    @pytest.mark.tc_id("TC-IMG-UPD-NEG-01")
    def test_tc_img_upd_neg_01_duplicate_and_blank_imaging_update_blocked(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-IMG-UPD-NEG-01: Update Imaging Record with Duplicate or Blank Name."""
        bio_img_update_page.attempt_imaging_duplicate_and_blank_update_blocked("TC-IMG-UPD-NEG-01")

    @pytest.mark.tc_id("TC-IMG-UPD-NEG-02")
    def test_tc_img_upd_neg_02_cancel_esc_reload_discards_edit(self, bio_img_update_page: RacBioImgUpdatePage):
        """TC-IMG-UPD-NEG-02: Discard Unsaved Edits via Cancel, Esc, or Page Refresh."""
        bio_img_update_page.attempt_cancel_esc_and_reload_discards_edit("TC-IMG-UPD-NEG-02")
