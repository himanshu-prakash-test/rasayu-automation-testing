"""
RAC Clinic Masters - Procedure, Certificates & Diet: READ Positive Test Suite (6 Tests).
Validates TC-PROC-READ-POS-01..02, TC-DIET-READ-POS-01..02, TC-CERT-READ-POS-01..02.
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
@pytest.mark.positive
class TestRacProcCertDietReadPos:
    """Positive Read suite for RAC Procedure, Certificates & Diet Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-PROC-READ-POS-01")
    def test_tc_proc_read_pos_01_tables_controls_and_isolation(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-PROC-READ-POS-01: Verify All 7 Procedure Sub-Master Tables, Sorting, History & RAC Toggle."""
        pcd_read_page.verify_procedure_tables_controls_and_isolation("TC-PROC-READ-POS-01")

    @pytest.mark.tc_id("TC-PROC-READ-POS-02")
    def test_tc_proc_read_pos_02_search_variants(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-PROC-READ-POS-02: Search Procedure Masters (Exact, Partial, Mixed-Case)."""
        pcd_read_page.verify_procedure_search_variants("TC-PROC-READ-POS-02")

    @pytest.mark.tc_id("TC-DIET-READ-POS-01")
    def test_tc_diet_read_pos_01_tables_controls_and_isolation(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-DIET-READ-POS-01: Verify All 3 Diet Sub-Master Tables, History, Pagination & RAC/DWC Toggle."""
        pcd_read_page.verify_diet_tables_controls_and_isolation("TC-DIET-READ-POS-01")

    @pytest.mark.tc_id("TC-DIET-READ-POS-02")
    def test_tc_diet_read_pos_02_search_variants(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-DIET-READ-POS-02: Search Diet Sub-Masters (Exact, Partial, Mixed-Case)."""
        pcd_read_page.verify_diet_search_variants("TC-DIET-READ-POS-02")

    @pytest.mark.tc_id("TC-CERT-READ-POS-01")
    def test_tc_cert_read_pos_01_tables_controls_and_isolation(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-CERT-READ-POS-01: Verify Certificate Tables, Sorting, History & RAC/DWC Toggle."""
        pcd_read_page.verify_certificate_tables_controls_and_isolation("TC-CERT-READ-POS-01")

    @pytest.mark.tc_id("TC-CERT-READ-POS-02")
    def test_tc_cert_read_pos_02_search_variants(self, pcd_read_page: RacProcCertDietReadPage):
        """TC-CERT-READ-POS-02: Search Certificate Types & Templates (Exact, Partial, Mixed-Case)."""
        pcd_read_page.verify_certificate_search_variants("TC-CERT-READ-POS-02")
