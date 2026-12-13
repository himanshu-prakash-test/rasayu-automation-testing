"""
RAC Clinic Masters - Biochemical & Imaging Module: READ Operation (Negative Test Suite).
Validates TC-IMG-READ-NEG-01 (1 Test Case).
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_bio_img'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.biochemical_and_imaging_module.pages.rac_bio_img_read_page import (
        RacBioImgReadPage,
    )
except ImportError:
    from ...pages.rac_bio_img_read_page import RacBioImgReadPage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.bio_img
@pytest.mark.read
@pytest.mark.negative
class TestRacBioImgReadNeg:
    """Negative Read test suite for RAC Biochemical & Imaging Masters (1 Test Case)."""

    @pytest.mark.tc_id("TC-IMG-READ-NEG-01")
    def test_tc_img_read_neg_01_nonexistent_and_special_char_search(self, bio_img_read_page: RacBioImgReadPage):
        """TC-IMG-READ-NEG-01: Search with Non-Existent, Special Characters, and Reset."""
        bio_img_read_page.verify_nonexistent_and_special_char_search_reset("TC-IMG-READ-NEG-01")
