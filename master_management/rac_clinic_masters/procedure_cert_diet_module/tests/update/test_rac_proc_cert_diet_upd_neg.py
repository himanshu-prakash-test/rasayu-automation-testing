"""
RAC Clinic Masters - Procedure, Certificates & Diet: UPDATE Negative Test Suite (6 Tests).
Validates TC-PROC-UPD-NEG-01..02, TC-DIET-UPD-NEG-01..02, TC-CERT-UPD-NEG-01..02.
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_proc_cert_diet'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_update_page import (
        RacProcCertDietUpdatePage,
    )
except ImportError:
    from ...pages.rac_proc_cert_diet_update_page import RacProcCertDietUpdatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.proc_cert_diet
@pytest.mark.update
@pytest.mark.negative
class TestRacProcCertDietUpdNeg:
    """Negative Update suite for RAC Procedure, Certificates & Diet Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-UPD-NEG-01")
    def test_tc_proc_upd_neg_01_duplicate_and_blank_update(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-PROC-UPD-NEG-01: Reject Duplicate or Blank Procedure Master Update."""
        pcd_update_page.attempt_procedure_duplicate_and_blank_update("TC-PROC-UPD-NEG-01")

    @pytest.mark.tc_id("TC-PROC-UPD-NEG-02")
    def test_tc_proc_upd_neg_02_cancel_esc_discard(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-PROC-UPD-NEG-02: Discard Procedure Update on Cancel Button or ESC Key."""
        pcd_update_page.attempt_procedure_cancel_esc_discard("TC-PROC-UPD-NEG-02")

    @pytest.mark.tc_id("TC-DIET-UPD-NEG-01")
    def test_tc_diet_upd_neg_01_duplicate_and_blank_update(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-DIET-UPD-NEG-01: Reject Duplicate or Blank Diet Master Update."""
        pcd_update_page.attempt_diet_duplicate_and_blank_update("TC-DIET-UPD-NEG-01")

    @pytest.mark.tc_id("TC-DIET-UPD-NEG-02")
    def test_tc_diet_upd_neg_02_cancel_esc_discard(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-DIET-UPD-NEG-02: Discard Diet Update on Cancel Button or ESC Key."""
        pcd_update_page.attempt_diet_cancel_esc_discard("TC-DIET-UPD-NEG-02")

    @pytest.mark.tc_id("TC-CERT-UPD-NEG-01")
    def test_tc_cert_upd_neg_01_duplicate_and_blank_update(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-CERT-UPD-NEG-01: Reject Duplicate or Blank Certificate Master Update."""
        pcd_update_page.attempt_certificate_duplicate_and_blank_update("TC-CERT-UPD-NEG-01")

    @pytest.mark.tc_id("TC-CERT-UPD-NEG-02")
    def test_tc_cert_upd_neg_02_cancel_esc_discard(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-CERT-UPD-NEG-02: Discard Certificate Update on Cancel Button or ESC Key."""
        pcd_update_page.attempt_certificate_cancel_esc_discard("TC-CERT-UPD-NEG-02")
