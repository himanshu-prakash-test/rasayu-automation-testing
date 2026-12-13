"""
RAC Clinic Masters - Biochemical & Imaging Module: DELETE Operation (Negative Test Suite).
Validates TC-IMG-DEL-NEG-01 (1 Test Case).
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_bio_img'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_delete_page import (
        RacBioImgDeletePage,
    )
except ImportError:
    from ...pages.rac_bio_img_delete_page import RacBioImgDeletePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.bio_img
@pytest.mark.delete
@pytest.mark.negative
class TestRacBioImgDelNeg:
    """Negative Delete test suite for RAC Biochemical & Imaging Masters (1 Test Case)."""

    @pytest.mark.tc_id("TC-IMG-DEL-NEG-01")
    def test_tc_img_del_neg_01_cancel_delete_keeps_record(self, bio_img_delete_page: RacBioImgDeletePage):
        """TC-IMG-DEL-NEG-01: Cancel Delete Confirmation Dialog."""
        bio_img_delete_page.verify_cancel_delete_keeps_record("TC-IMG-DEL-NEG-01")
