"""
Page Object Models package for RAC Clinic Masters - Biochemical & Imaging Module.
"""
from .rac_bio_img_base_page import RacBioImgBasePage
from .rac_bio_img_create_page import RacBioImgCreatePage
from .rac_bio_img_read_page import RacBioImgReadPage
from .rac_bio_img_update_page import RacBioImgUpdatePage
from .rac_bio_img_delete_page import RacBioImgDeletePage

__all__ = [
    "RacBioImgBasePage",
    "RacBioImgCreatePage",
    "RacBioImgReadPage",
    "RacBioImgUpdatePage",
    "RacBioImgDeletePage",
]
