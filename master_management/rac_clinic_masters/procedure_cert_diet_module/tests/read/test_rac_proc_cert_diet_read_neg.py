"""
RAC Clinic Masters - Procedure, Certificates & Diet: READ Negative Test Suite (3 Tests).
Validates TC-PROC-READ-NEG-01, TC-DIET-READ-NEG-01, TC-CERT-READ-NEG-01.
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_proc_cert_diet'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_read_page import (
        RacProcCertDietReadPage,
    )
except ImportError:
    from ...pages.rac_proc_cert_diet_read_page import RacProcCertDietReadPage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.proc_cert_diet
@pytest.mark.read
@pytest.mark.negative
class TestRacProcCertDietReadNeg:
    """Negative Read suite for RAC Procedure, Certificates & Diet Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-READ-NEG-01")
    def test_tc_proc_read_neg_01_nonexistent_special_reset(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-PROC-READ-NEG-01: Procedure Search with Non-Existent/Special Chars & Reset."""
        pcd_read_page.verify_procedure_nonexistent_and_reset("TC-PROC-READ-NEG-01")

    @pytest.mark.tc_id("TC-DIET-READ-NEG-01")
    def test_tc_diet_read_neg_01_nonexistent_special_reset(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-DIET-READ-NEG-01: Diet Search with Non-Existent/Special Chars & Reset."""
        pcd_read_page.verify_diet_nonexistent_and_reset("TC-DIET-READ-NEG-01")

    @pytest.mark.tc_id("TC-CERT-READ-NEG-01")
    def test_tc_cert_read_neg_01_nonexistent_special_reset(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-CERT-READ-NEG-01: Certificate Search with Non-Existent/Special Chars & Reset."""
        pcd_read_page.verify_certificate_nonexistent_and_reset("TC-CERT-READ-NEG-01")
