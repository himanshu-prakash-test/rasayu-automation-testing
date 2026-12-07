"""
Page Objects for DWC Clinic - All Other Remaining Modules.
"""
from .dwc_master_base_page import DwcMasterBasePage
from .dwc_all_master_page import DwcAllMasterPage
from .dwc_all_read_page import DwcAllReadPage
from .dwc_all_update_page import DwcAllUpdatePage
from .dwc_all_delete_page import DwcAllDeletePage

__all__ = [
    "DwcMasterBasePage",
    "DwcAllMasterPage",
    "DwcAllReadPage",
    "DwcAllUpdatePage",
    "DwcAllDeletePage",
]
