"""
RAC Clinic Masters - Procedure, Certificates & Diet: CREATE Positive Test Suite (7 Tests).
Validates TC-PROC-CREATE-POS-01..02, TC-DIET-CREATE-POS-01..03, TC-CERT-CREATE-POS-01..02.
Strictly 100% Zero Hardcoding: dynamically loads all inputs from 'CRUDrac_proc_cert_diet'.
"""
import pytest

try:
    from master_management.rac_clinic_masters.procedure_cert_diet_module.pages.rac_proc_cert_diet_create_page import (
        RacProcCertDietCreatePage,
    )
except ImportError:
    from ...pages.rac_proc_cert_diet_create_page import RacProcCertDietCreatePage


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.proc_cert_diet
@pytest.mark.create
@pytest.mark.positive
class TestRacProcCertDietCreatePos:
    """Positive Create suite for RAC Procedure, Certificates & Diet Masters (7 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-CREATE-POS-01")
    def test_tc_proc_create_pos_01_all_procedure_submasters(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-PROC-CREATE-POS-01: Create Valid Procedure Master Records Across Sub-Masters."""
        pcd_create_page.create_all_procedure_submasters("TC-PROC-CREATE-POS-01")

    @pytest.mark.tc_id("TC-PROC-CREATE-POS-02")
    def test_tc_proc_create_pos_02_linked_procedure_and_laterality(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-PROC-CREATE-POS-02: Create Linked Procedure Type & Joint Laterality Records."""
        pcd_create_page.create_linked_procedure_and_laterality("TC-PROC-CREATE-POS-02")

    @pytest.mark.tc_id("TC-DIET-CREATE-POS-01")
    def test_tc_diet_create_pos_01_language_master(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-DIET-CREATE-POS-01: Create Valid Active Language Master Record."""
        pcd_create_page.create_diet_language_master("TC-DIET-CREATE-POS-01")

    @pytest.mark.tc_id("TC-DIET-CREATE-POS-02")
    def test_tc_diet_create_pos_02_diet_chart_template(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-DIET-CREATE-POS-02: Create Diet Chart Template Linked to Active Language Master."""
        pcd_create_page.create_diet_chart_template("TC-DIET-CREATE-POS-02")

    @pytest.mark.tc_id("TC-DIET-CREATE-POS-03")
    def test_tc_diet_create_pos_03_disease_diet_chart_mapping(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-DIET-CREATE-POS-03: Create Disease Diet Chart Mapping with Multiple Templates."""
        pcd_create_page.create_multi_template_disease_diet_mapping("TC-DIET-CREATE-POS-03")

    @pytest.mark.tc_id("TC-CERT-CREATE-POS-01")
    def test_tc_cert_create_pos_01_certificate_type(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-CERT-CREATE-POS-01: Create Valid Active Certificate Type Master Record."""
        pcd_create_page.create_certificate_type("TC-CERT-CREATE-POS-01")

    @pytest.mark.tc_id("TC-CERT-CREATE-POS-02")
    def test_tc_cert_create_pos_02_certificate_template_placeholders(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-CERT-CREATE-POS-02: Create Certificate Template with Dynamic Placeholders."""
        pcd_create_page.create_certificate_template_with_placeholders("TC-CERT-CREATE-POS-02")
