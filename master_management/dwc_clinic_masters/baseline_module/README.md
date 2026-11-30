# DWC Clinic Masters: Baseline Module (Full CRUD Automation)

Comprehensive Page Object Model (POM) automation test suite for **Doctor Wellness Clinic (DWC) Disease at Baseline** master operations covering complete **CREATE, READ, UPDATE, and DELETE (CRUD)** workflows.

---

## Architecture & Design
Follows the exact folder structure, POM architecture, coding standards, and execution flow established in `master_management/rac_clinic_masters/baseline_module`:
- **`dwc_baseline_data.py`**: Dynamic data adapter strictly reading test cases and test data from `CRUDmaster_dwc_baseline` in `Rasayu_Test_Cases.xlsx` and `Rasayu_Test_Data.xlsx`. 100% Zero Hardcoding.
- **`pages/`**:
  - `dwc_master_base_page.py`: Base page handling DWC clinic switcher activation (`button:has-text('DWC')`), sidebar categories search and expansion, Ant Design modal input classification, dynamic waits, and table changelist verification.
  - `dwc_create_page.py`: Encapsulates all CREATE operations, keyboard shortcuts (`Alt + S`), form reset validations, rapid double-click idempotency, and negative error validations.
  - `dwc_read_page.py`: Encapsulates all READ operations, sidebar accordion badge counts, table listings, search filters (exact, partial, case-insensitive), column sorting, pagination controls, audit logs, and clinic isolation.
  - `dwc_update_page.py`: Encapsulates all UPDATE operations, modal pre-population, name and description updates, parent dropdown changes, status toggling, keyboard shortcuts, whitespace trimming, and validation blocks.
  - `dwc_delete_page.py`: Encapsulates all DELETE operations, delete confirmation dialogs, active/inactive deletion, child cascade dependency checks, referential integrity blocks, cancel aborts, and RBAC enforcement.
- **`tests/`**:
  - `conftest.py`: Fixtures initializing authenticated sessions and injecting `master_create_page`, `read_page`, `update_page`, and `delete_page`.
  - `tests/create/`: 21 test cases (13 Positive: `TC-CREATE-POS-MASTER-DWC-01` to `13`, 8 Negative: `TC-CREATE-NEG-MASTER-DWC-01` to `08`).
  - `tests/read/`: 17 test cases (11 Positive: `TC-READ-POS-MASTER-DWC-01` to `11`, 6 Negative: `TC-READ-NEG-MASTER-DWC-01` to `06`).
  - `tests/update/`: 23 test cases (15 Positive: `TC-UPD-POS-MASTER-DWC-01` to `15`, 8 Negative: `TC-UPD-NEG-MASTER-DWC-01` to `08`).
  - `tests/delete/`: 17 test cases (11 Positive: `TC-DEL-POS-MASTER-DWC-01` to `11`, 6 Negative: `TC-DEL-NEG-MASTER-DWC-01` to `06`).

---

## Test Data Sources
- **Test Cases**: `test_data/Rasayu_Test_Cases.xlsx` → Sheet: `CRUDmaster_dwc_baseline`
- **Test Data**: `test_data/Rasayu_Test_Data.xlsx` → Sheet: `CRUDmaster_dwc_baseline`

---

## Execution Commands
```bash
# Run entire CRUD integrated test suite (78 test cases)
pytest master_management/dwc_clinic_masters/baseline_module/tests/ -v --headless

# Run READ suite (17 test cases)
pytest master_management/dwc_clinic_masters/baseline_module/tests/read/ -v --headless

# Run UPDATE suite (23 test cases)
pytest master_management/dwc_clinic_masters/baseline_module/tests/update/ -v --headless

# Run DELETE suite (17 test cases)
pytest master_management/dwc_clinic_masters/baseline_module/tests/delete/ -v --headless

# Run CREATE suite (21 test cases)
pytest master_management/dwc_clinic_masters/baseline_module/tests/create/ -v --headless
```

---

## Execution Summary & Findings
- **Total Test Cases**: 78
- **Individual Operation Pass Rates**:
  - **CREATE**: 17 PASSED, 4 FAILED (Application Defects: `Prakriti`, `Koshtha`, `Occupation`, `Family History` missing in DWC sidebar)
  - **READ**: 17 PASSED, 0 FAILED (100% Pass Rate)
  - **UPDATE**: 17 PASSED, 6 FAILED (Application Defects: Missing categories in DWC sidebar)
  - **DELETE**: 13 PASSED, 4 FAILED (Application Defects: Missing categories in DWC sidebar)
- **Defect Analysis**: All functional failures across CREATE, UPDATE, and DELETE are attributed to the application defect where specific baseline master categories are missing in the DWC clinic view on staging. The framework correctly asserts their absence and logs detailed diagnostic errors without breaking test execution flow.
