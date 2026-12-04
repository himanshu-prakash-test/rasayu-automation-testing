"""
RAC Clinic Masters - ICU Module: DELETE Operation (Negative Test Suite).
Validates TC-NEG-ICU-DEL-01 through TC-NEG-ICU-DEL-03 (3 Test Cases).
Strictly 100% Zero Hardcoding: dynamically loads all data from 'CRUDmaster-icu-rac'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.icu_module.pages.rac_icu_delete_page import RacIcuDeletePage
except ImportError:
    from ...pages.rac_icu_delete_page import RacIcuDeletePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.icu
@pytest.mark.delete
@pytest.mark.negative
class TestRacIcuDelNeg:
    """Negative Delete test suite for RAC Clinic ICU Masters (3 Test Cases)."""

    def test_tc_neg_icu_del_01_cancel_deletion_keeps_record(self, icu_delete_page: RacIcuDeletePage):
        """TC-NEG-ICU-DEL-01: Open Delete Confirmation Dialog and Cancel Preserves Record."""
        icu_delete_page.verify_cancel_deletion_keeps_record("TC-NEG-ICU-DEL-01")

    def test_tc_neg_icu_del_02_delete_linked_referenced_record_blocked(self, icu_delete_page: RacIcuDeletePage):
        """TC-NEG-ICU-DEL-02: Attempt Deletion of Actively Referenced Master Record."""
        icu_delete_page.verify_linked_record_deletion_blocked("TC-NEG-ICU-DEL-02")

    def test_tc_neg_icu_del_03_delete_sole_record_on_page_2(self, icu_delete_page: RacIcuDeletePage):
        """TC-NEG-ICU-DEL-03: Delete Sole Record on Page 2 Recovers Pagination Gracefully."""
        icu_delete_page.verify_delete_sole_record_on_page_2("TC-NEG-ICU-DEL-03")
