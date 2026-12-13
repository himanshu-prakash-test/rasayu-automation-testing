"""
RAC Clinic Masters - Biochemical & Imaging Module: DELETE Operation (Positive Test Suite).
Validates TC-BIO-DEL-POS-01 and TC-IMG-DEL-POS-01..02 (3 Test Cases).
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
@pytest.mark.positive
class TestRacBioImgDelPos:
    """Positive Delete test suite for RAC Biochemical & Imaging Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-BIO-DEL-POS-01")
    def test_tc_bio_del_pos_01_delete_unlinked_biochemical_report(self, bio_img_delete_page: RacBioImgDeletePage):
        """TC-BIO-DEL-POS-01: Delete Unlinked Biochemical Report Record."""
        bio_img_delete_page.delete_unlinked_biochemical_report("TC-BIO-DEL-POS-01")

    @pytest.mark.tc_id("TC-IMG-DEL-POS-01")
    def test_tc_img_del_pos_01_delete_unlinked_imaging_anatomy(self, bio_img_delete_page: RacBioImgDeletePage):
        """TC-IMG-DEL-POS-01: Delete Unlinked Standalone Imaging Record."""
        bio_img_delete_page.delete_unlinked_imaging_anatomy("TC-IMG-DEL-POS-01")

    @pytest.mark.tc_id("TC-IMG-DEL-POS-02")
    def test_tc_img_del_pos_02_delete_disease_diagnostic_mapping_only(self, bio_img_delete_page: RacBioImgDeletePage):
        """TC-IMG-DEL-POS-02: Delete Disease Diagnostic Test Mapping."""
        bio_img_delete_page.delete_disease_diagnostic_mapping_only("TC-IMG-DEL-POS-02")
