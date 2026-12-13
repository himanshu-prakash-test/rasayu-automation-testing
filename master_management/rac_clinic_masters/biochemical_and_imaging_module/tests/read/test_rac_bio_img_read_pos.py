"""
RAC Clinic Masters - Biochemical & Imaging Module: READ Operation (Positive Test Suite).
Validates TC-BIO-READ-POS-01 and TC-IMG-READ-POS-01..04 (5 Test Cases).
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
@pytest.mark.positive
class TestRacBioImgReadPos:
    """Positive Read test suite for RAC Biochemical & Imaging Masters (5 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-READ-POS-01")
    def test_tc_bio_read_pos_01_biochemical_grids_and_placeholders(self, bio_img_read_page: RacBioImgReadPage):
        """TC-BIO-READ-POS-01: List View Rendering & Empty Description Placeholder."""
        bio_img_read_page.verify_biochemical_grids_and_placeholders("TC-BIO-READ-POS-01")

    @pytest.mark.tc_id("TC-IMG-READ-POS-01")
    def test_tc_img_read_pos_01_all_imaging_submasters_listing(self, bio_img_read_page: RacBioImgReadPage):
        """TC-IMG-READ-POS-01: Imaging Sub-Masters Grid Listing & Status Display."""
        bio_img_read_page.verify_all_imaging_submasters_listing("TC-IMG-READ-POS-01")

    @pytest.mark.tc_id("TC-IMG-READ-POS-02")
    def test_tc_img_read_pos_02_exact_partial_mixed_case_search(self, bio_img_read_page: RacBioImgReadPage):
        """TC-IMG-READ-POS-02: Search Functionality - Exact, Partial, and Case-Insensitive."""
        bio_img_read_page.verify_exact_partial_mixed_case_search("TC-IMG-READ-POS-02")

    @pytest.mark.tc_id("TC-IMG-READ-POS-03")
    def test_tc_img_read_pos_03_pagination_page_size_sorting_history(self, bio_img_read_page: RacBioImgReadPage):
        """TC-IMG-READ-POS-03: Pagination, Page Size Selection, Sorting, and History Modal."""
        bio_img_read_page.verify_pagination_sorting_and_history_modal("TC-IMG-READ-POS-03")

    @pytest.mark.tc_id("TC-IMG-READ-POS-04")
    def test_tc_img_read_pos_04_rac_vs_dwc_clinic_isolation(self, bio_img_read_page: RacBioImgReadPage):
        """TC-IMG-READ-POS-04: Clinic Toggle Data Isolation Verification (RAC vs DWC)."""
        bio_img_read_page.verify_rac_vs_dwc_clinic_isolation("TC-IMG-READ-POS-04")
