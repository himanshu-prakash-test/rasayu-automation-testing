# RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires Module

Automated Playwright + Pytest suite covering all **39 Test Cases** (**21 Positive**, **18 Negative**) across the **10 sub-modules** under **AYURVEDIC (1)**, **CASE CLOSURE (6)**, and **QUESTIONNAIRES (3)** for **RAC Clinic Masters** (`/masters`).

## Source of Truth (100% Zero Hardcoding)
- Excel Test Cases: `test_data/Rasayu_Test_Cases.xlsx` -> Sheet **`CRUDrac_ayu_cc_ques`**
- Excel Test Data: `test_data/Rasayu_Test_Data.xlsx` -> Sheet **`CRUDrac_ayu_cc_ques`**

## Structure
- `rac_ayu_cc_ques_data.py` — Dynamic Excel data loader and payload parser
- `pages/` — Page Object Models (`rac_ayu_cc_ques_base_page.py`, `rac_ayu_cc_ques_create_page.py`, `rac_ayu_cc_ques_read_page.py`, `rac_ayu_cc_ques_update_page.py`, `rac_ayu_cc_ques_delete_page.py`)
- `tests/` — CRUD positive & negative test suites under `create/`, `read/`, `update/`, `delete/` + `acq_fixtures.py`
- `screenshots/` — Module-isolated runtime screenshots (parallel safe)

## Running Tests
```bash
pytest master_management/rac_clinic_masters/ayurvedic_case-closure_ques_module/tests --headless
pytest -m "rac and ayu_cc_ques and positive" --headless
```
