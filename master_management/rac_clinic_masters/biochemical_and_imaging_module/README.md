# RAC Clinic Masters - Biochemical & Imaging Module

Automated Playwright + Pytest suite covering all **27 Test Cases** (**17 Positive**, **10 Negative**) across the **10 sub-modules** under **BIOCHEMICAL & IMAGING (10)** for **RAC Clinic Masters** (`/masters`).

## Source of Truth (100% Zero Hardcoding)
- Excel Test Cases: `test_data/Rasayu_Test_Cases.xlsx` -> Sheet **`CRUDrac_bio_img`**
- Excel Test Data: `test_data/Rasayu_Test_Data.xlsx` -> Sheet **`CRUDrac_bio_img`**

## Structure
- `rac_bio_img_data.py` — Dynamic Excel data loader and payload parser
- `pages/` — Page Object Models (`rac_bio_img_base_page.py`, `rac_bio_img_create_page.py`, `rac_bio_img_read_page.py`, `rac_bio_img_update_page.py`, `rac_bio_img_delete_page.py`)
- `tests/` — CRUD positive & negative test suites under `create/`, `read/`, `update/`, `delete/`
- `screenshots/` — Module-isolated runtime screenshots (parallel safe)

## Running Tests
```bash
pytest master_management/rac_clinic_masters/biochemical_and_imaging_module/tests --headless
pytest -m "rac and bio_img and positive" --headless
```
