"""
RAC Clinic Masters - Procedure, Certificates & Diet: UPDATE Positive Test Suite (6 Tests).
Validates TC-PROC-UPD-POS-01..02, TC-DIET-UPD-POS-01..02, TC-CERT-UPD-POS-01..02.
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
@pytest.mark.positive
class TestRacProcCertDietUpdPos:
    """Positive Update suite for RAC Procedure, Certificates & Diet Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-UPD-POS-01")
    def test_tc_proc_upd_pos_01_update_procedure_record_details(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-PROC-UPD-POS-01: Update Procedure Record Name, Description, Code & Status."""
        pcd_update_page.update_procedure_record_details("TC-PROC-UPD-POS-01")

    @pytest.mark.tc_id("TC-PROC-UPD-POS-02")
    def test_tc_proc_upd_pos_02_deactivate_procedure_downstream(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-PROC-UPD-POS-02: Deactivate Procedure Record and Verify Downstream Dropdown Behavior."""
        pcd_update_page.deactivate_procedure_and_verify_downstream("TC-PROC-UPD-POS-02")

    @pytest.mark.tc_id("TC-DIET-UPD-POS-01")
    def test_tc_diet_upd_pos_01_update_language_template_mapping(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-DIET-UPD-POS-01: Update Language Name, Diet Chart Template & Disease Mapping."""
        pcd_update_page.update_diet_language_template_and_mapping("TC-DIET-UPD-POS-01")

    @pytest.mark.tc_id("TC-DIET-UPD-POS-02")
    def test_tc_diet_upd_pos_02_deactivate_diet_downstream(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-DIET-UPD-POS-02: Deactivate Diet Record and Verify Downstream Availability."""
        pcd_update_page.deactivate_diet_and_verify_downstream("TC-DIET-UPD-POS-02")

    @pytest.mark.tc_id("TC-CERT-UPD-POS-01")
    def test_tc_cert_upd_pos_01_update_certificate_type_and_template(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-CERT-UPD-POS-01: Update Certificate Type & Template Body Dynamic Placeholders."""
        pcd_update_page.update_certificate_type_and_template_placeholders("TC-CERT-UPD-POS-01")

    @pytest.mark.tc_id("TC-CERT-UPD-POS-02")
    def test_tc_cert_upd_pos_02_deactivate_certificate_downstream(self, pcd_update_page: RacProcCertDietUpdatePage):
        """TC-CERT-UPD-POS-02: Deactivate Certificate Record and Verify Downstream Availability."""
        pcd_update_page.deactivate_certificate_and_verify_downstream("TC-CERT-UPD-POS-02")
