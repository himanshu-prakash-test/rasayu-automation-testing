# RAC Clinic Masters - Procedure, Certificates & Diet Module

Automated Playwright + Pytest suite covering all **40 Test Cases** (**22 Positive**, **18 Negative**) across the **12 sub-modules** under **PROCEDURE (7)**, **CERTIFICATES (2)**, and **DIET (3)** for **RAC Clinic Masters** (`/masters`).

## Source of Truth (100% Zero Hardcoding)
- Excel Test Cases: `test_data/Rasayu_Test_Cases.xlsx` -> Sheet **`CRUDrac_proc_cert_diet`**
- Excel Test Data: `test_data/Rasayu_Test_Data.xlsx` -> Sheet **`CRUDrac_proc_cert_diet`**

## Structure
- `rac_proc_cert_diet_data.py` — Dynamic Excel data loader and payload parser
- `pages/` — Page Object Models (`rac_proc_cert_diet_base_page.py`, `rac_proc_cert_diet_create_page.py`, `rac_proc_cert_diet_read_page.py`, `rac_proc_cert_diet_update_page.py`, `rac_proc_cert_diet_delete_page.py`)
- `tests/` — CRUD positive & negative test suites under `create/`, `read/`, `update/`, `delete/`
- `screenshots/` — Module-isolated runtime screenshots (parallel safe)

## Running Tests
```bash
pytest master_management/rac_clinic_masters/procedure_cert_diet_module/tests --headless
pytest -m "rac and proc_cert_diet and positive" --headless
```
