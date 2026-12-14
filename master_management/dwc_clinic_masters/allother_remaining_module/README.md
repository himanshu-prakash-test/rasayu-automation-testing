# DWC Clinic Masters – All Other Remaining Modules (CRUD Suite)

## Overview
This module automates the full **CRUD** operations (**CREATE, READ, UPDATE, DELETE**) for all remaining **Doctor Wellness Clinic (DWC)** Master Data accordions on the Rasayu Clinical Portal (`/masters`), following the folder structure, POM architecture, and coding standards of `master_management/dwc_clinic_masters/visit_module`.

All test cases and test data are retrieved strictly and dynamically from:
- **Test Cases**: `test_data/Rasayu_Test_Cases.xlsx` → `CRUDmaster_dwc_all`
- **Test Data**: `test_data/Rasayu_Test_Data.xlsx` → `CRUDmaster_dwc_all`

---

## Architecture & Structure
```
master_management/dwc_clinic_masters/allother_remaining_module/
├── README.md
├── __init__.py
├── dwc_all_data.py                  # Excel dynamic data adapter (CRUDmaster_dwc_all)
├── pages/
│   ├── __init__.py
│   ├── dwc_all_master_page.py       # CREATE POM (inherits shared DwcMasterBasePage from baseline_module)
│   ├── dwc_all_read_page.py         # READ POM
│   ├── dwc_all_update_page.py       # UPDATE POM
│   └── dwc_all_delete_page.py       # DELETE POM
├── screenshots/
│   └── .gitignore
└── tests/
    ├── __init__.py
    ├── conftest.py                  # Fixtures (dwc_all_page, read_page, update_page, delete_page)
    ├── create/
    │   ├── __init__.py
    │   ├── test_dwc_all_create_pos.py  # 8 Positive Test Cases
    │   └── test_dwc_all_create_neg.py  # 4 Negative Test Cases
    ├── read/
    │   ├── __init__.py
    │   ├── test_dwc_all_read_pos.py    # 8 Positive Test Cases
    │   └── test_dwc_all_read_neg.py    # 4 Negative Test Cases
    ├── update/
    │   ├── __init__.py
    │   ├── test_dwc_all_upd_pos.py     # 6 Positive Test Cases
    │   └── test_dwc_all_upd_neg.py     # 4 Negative Test Cases
    └── delete/
        ├── __init__.py
        ├── test_dwc_all_del_pos.py     # 5 Positive Test Cases
        └── test_dwc_all_del_neg.py     # 4 Negative Test Cases
```

---

## Execution Commands
```bash
# Full CRUD Integrated Regression (43 tests)
CI=1 pytest master_management/dwc_clinic_masters/allother_remaining_module/tests/ -v --tb=short

# Individual Operations
CI=1 pytest master_management/dwc_clinic_masters/allother_remaining_module/tests/create/ -v --tb=short
CI=1 pytest master_management/dwc_clinic_masters/allother_remaining_module/tests/read/ -v --tb=short
CI=1 pytest master_management/dwc_clinic_masters/allother_remaining_module/tests/update/ -v --tb=short
CI=1 pytest master_management/dwc_clinic_masters/allother_remaining_module/tests/delete/ -v --tb=short
```
