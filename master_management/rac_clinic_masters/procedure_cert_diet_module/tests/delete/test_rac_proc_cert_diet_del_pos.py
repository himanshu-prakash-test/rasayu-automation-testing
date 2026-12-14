"""
RAC Clinic Masters - Procedure, Certificates & Diet: DELETE Positive Test Suite (3 Tests).
Validates TC-PROC-DEL-POS-01, TC-DIET-DEL-POS-01, TC-CERT-DEL-POS-01.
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
@pytest.mark.positive
class TestRacProcCertDietDelPos:
    """Positive Delete suite for RAC Procedure, Certificates & Diet Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-DEL-POS-01")
    def test_tc_proc_del_pos_01_delete_unlinked_procedure(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-PROC-DEL-POS-01: Delete Unlinked Procedure Sub-Master Record and Confirm Removal."""
        pcd_delete_page.delete_unlinked_procedure_record("TC-PROC-DEL-POS-01")

    @pytest.mark.tc_id("TC-DIET-DEL-POS-01")
    def test_tc_diet_del_pos_01_delete_unlinked_diet_record(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-DIET-DEL-POS-01: Delete Unlinked Diet Language or Mapping Record and Confirm Removal."""
        pcd_delete_page.delete_unlinked_diet_language_or_mapping("TC-DIET-DEL-POS-01")

    @pytest.mark.tc_id("TC-CERT-DEL-POS-01")
    def test_tc_cert_del_pos_01_delete_unlinked_certificate_type(self, pcd_delete_page: RacProcCertDietDeletePage):
        """TC-CERT-DEL-POS-01: Delete Unlinked Certificate Type Record and Confirm Removal."""
        pcd_delete_page.delete_unlinked_certificate_type("TC-CERT-DEL-POS-01")
