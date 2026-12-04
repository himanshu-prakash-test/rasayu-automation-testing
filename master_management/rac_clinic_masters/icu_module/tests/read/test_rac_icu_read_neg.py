"""
RAC Clinic Masters - ICU Module: READ Operation (Negative Test Suite).
Validates TC-NEG-ICU-READ-01 through TC-NEG-ICU-READ-04 (4 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_read_page import RacIcuReadPage
except ImportError:
    from ...pages.rac_icu_read_page import RacIcuReadPage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.read
@pytest.mark.negative
class TestRacIcuReadNeg:
    """Negative Read test suite for RAC Clinic ICU Masters (4 Test Cases)."""

    def test_tc_neg_icu_read_01_table_non_matching_search(self, icu_read_page: RacIcuReadPage):
        """TC-NEG-ICU-READ-01: Table Search with Non-Matching Keyword Renders Empty State."""
        icu_read_page.verify_table_non_matching_search("TC-NEG-ICU-READ-01")

    def test_tc_neg_icu_read_02_sidebar_non_matching_search(self, icu_read_page: RacIcuReadPage):
        """TC-NEG-ICU-READ-02: Sidebar Search with Non-Matching Master Name."""
        icu_read_page.verify_sidebar_non_matching_search("TC-NEG-ICU-READ-02")

    def test_tc_neg_icu_read_03_single_page_pagination_disabled(self, icu_read_page: RacIcuReadPage):
        """TC-NEG-ICU-READ-03: Pagination Buttons Disabled on Single-Page Dataset."""
        icu_read_page.verify_single_page_pagination_disabled("TC-NEG-ICU-READ-03")

    def test_tc_neg_icu_read_04_rac_vs_dwc_clinic_isolation(self, icu_read_page: RacIcuReadPage):
        """TC-NEG-ICU-READ-04: RAC vs. DWC Toggle Isolation for ICU Masters."""
        icu_read_page.verify_rac_vs_dwc_clinic_isolation("TC-NEG-ICU-READ-04")
