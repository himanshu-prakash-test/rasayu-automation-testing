"""
RAC Clinic Masters - Procedure, Certificates & Diet: CREATE Negative Test Suite (6 Tests).
Validates TC-PROC-CREATE-NEG-01..02, TC-DIET-CREATE-NEG-01..02, TC-CERT-CREATE-NEG-01..02.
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
@pytest.mark.negative
class TestRacProcCertDietCreateNeg:
    """Negative Create suite for RAC Procedure, Certificates & Diet Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-CREATE-NEG-01")
    def test_tc_proc_create_neg_01_mandatory_field_validation(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-PROC-CREATE-NEG-01: Mandatory Field & Parent Dropdown Validation on Procedure Create."""
        pcd_create_page.attempt_procedure_mandatory_empty("TC-PROC-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-PROC-CREATE-NEG-02")
    def test_tc_proc_create_neg_02_duplicate_prevention(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-PROC-CREATE-NEG-02: Duplicate Procedure Prevention (Case-Insensitive & Whitespace)."""
        pcd_create_page.attempt_procedure_duplicate_blocked("TC-PROC-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-DIET-CREATE-NEG-01")
    def test_tc_diet_create_neg_01_mandatory_field_validation(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-DIET-CREATE-NEG-01: Mandatory Field Validation Across Diet Sub-Masters."""
        pcd_create_page.attempt_diet_mandatory_empty("TC-DIET-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-DIET-CREATE-NEG-02")
    def test_tc_diet_create_neg_02_duplicate_prevention(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-DIET-CREATE-NEG-02: Duplicate Language & Diet Chart Template Prevention."""
        pcd_create_page.attempt_diet_duplicate_blocked("TC-DIET-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-CERT-CREATE-NEG-01")
    def test_tc_cert_create_neg_01_mandatory_field_validation(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-CERT-CREATE-NEG-01: Mandatory Field & Type Selection Validation on Certificate Create."""
        pcd_create_page.attempt_certificate_mandatory_empty("TC-CERT-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-CERT-CREATE-NEG-02")
    def test_tc_cert_create_neg_02_duplicate_prevention(self, pcd_create_page: RacProcCertDietCreatePage):
        """TC-CERT-CREATE-NEG-02: Duplicate Certificate Type & Template Prevention."""
        pcd_create_page.attempt_certificate_duplicate_blocked("TC-CERT-CREATE-NEG-02")
