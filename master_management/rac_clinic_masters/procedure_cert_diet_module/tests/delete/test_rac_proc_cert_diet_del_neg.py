"""
RAC Clinic Masters - Procedure, Certificates & Diet: DELETE Negative Test Suite (3 Tests).
Validates TC-PROC-DEL-NEG-01, TC-DIET-DEL-NEG-01, TC-CERT-DEL-NEG-01.
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_proc_cert_diet'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_delete_page import (
        RacProcCertDietDeletePage,
    )
except ImportError:
    from ...pages.rac_proc_cert_diet_delete_page import RacProcCertDietDeletePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.proc_cert_diet
@pytest.mark.delete
@pytest.mark.negative
class TestRacProcCertDietDelNeg:
    """Negative Delete suite for RAC Procedure, Certificates & Diet Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-DEL-NEG-01")
    def test_tc_proc_del_neg_01_cancel_procedure_deletion(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-PROC-DEL-NEG-01: Cancel Procedure Deletion Confirmation and Verify Retention."""
        pcd_delete_page.verify_cancel_procedure_deletion("TC-PROC-DEL-NEG-01")

    @pytest.mark.tc_id("TC-DIET-DEL-NEG-01")
    def test_tc_diet_del_neg_01_cancel_diet_deletion(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-DIET-DEL-NEG-01: Cancel Diet Deletion Confirmation and Verify Retention."""
        pcd_delete_page.verify_cancel_diet_deletion("TC-DIET-DEL-NEG-01")

    @pytest.mark.tc_id("TC-CERT-DEL-NEG-01")
    def test_tc_cert_del_neg_01_cancel_certificate_deletion(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-CERT-DEL-NEG-01: Cancel Certificate Deletion Confirmation and Verify Retention."""
        pcd_delete_page.verify_cancel_certificate_deletion("TC-CERT-DEL-NEG-01")
