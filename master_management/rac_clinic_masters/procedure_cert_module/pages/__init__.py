"""
Page Object Models for RAC Clinic Masters - Procedure, Certificates & Diet Module.
"""
from .rac_proc_cert_diet_base_page import RacProcCertDietBasePage
from .rac_proc_cert_diet_create_page import RacProcCertDietCreatePage
from .rac_proc_cert_diet_read_page import RacProcCertDietReadPage
from .rac_proc_cert_diet_update_page import RacProcCertDietUpdatePage
from .rac_proc_cert_diet_delete_page import RacProcCertDietDeletePage

__all__ = [
    "RacProcCertDietBasePage",
    "RacProcCertDietCreatePage",
    "RacProcCertDietReadPage",
    "RacProcCertDietUpdatePage",
    "RacProcCertDietDeletePage",
]
