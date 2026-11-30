# DWC Clinic Masters – On Examination Module Automation (CRUD Suite)

## Overview
This module automates the full end-to-end **CRUD** operations (**CREATE, READ, UPDATE, DELETE**) for the **On Examination Masters** under **Doctor Wellness Clinic (DWC)** on the Rasayu Clinical Portal (`https://rasayu-stg.corecotechnologies.com/masters`).

All test cases, scenarios, and test data are retrieved strictly and dynamically from the approved Excel workbooks without hardcoding:
- **Test Cases**: `test_data/Rasayu_Test_Cases.xlsx` → `CRUDmaster_dwc_on_examination`
- **Test Data**: `test_data/Rasayu_Test_Data.xlsx` → `CRUDmaster_dwc_on_examination`

---

## Architecture & Structure
```
master_management/dwc_clinic_masters/onexam_module/
├── README.md
├── __init__.py
├── dwc_onexam_data.py               # Excel dynamic data adapter for CRUD
├── pages/
│   ├── __init__.py
│   ├── dwc_onexam_base_page.py      # Base POM for DWC On Examination
│   ├── dwc_onexam_create_page.py    # Dedicated CREATE POM
│   ├── dwc_onexam_read_page.py      # Dedicated READ POM
│   ├── dwc_onexam_update_page.py    # Dedicated UPDATE POM
│   └── dwc_onexam_delete_page.py    # Dedicated DELETE POM
└── tests/
    ├── __init__.py
    ├── conftest.py                  # Fixtures (create_page, read_page, update_page, delete_page)
    ├── create/
    │   ├── __init__.py
    │   ├── test_dwc_onexam_create_pos.py  # 6 Positive Test Cases
    │   └── test_dwc_onexam_create_neg.py  # 2 Negative Test Cases
    ├── read/
    │   ├── __init__.py
    │   ├── test_dwc_onexam_read_pos.py    # 3 Positive Test Cases
    │   └── test_dwc_onexam_read_neg.py    # 1 Negative Test Case
    ├── update/
    │   ├── __init__.py
    │   ├── test_dwc_onexam_upd_pos.py     # 3 Positive Test Cases
    │   └── test_dwc_onexam_upd_neg.py     # 1 Negative Test Case
    └── delete/
        ├── __init__.py
        ├── test_dwc_onexam_del_pos.py     # 2 Positive Test Cases
        └── test_dwc_onexam_del_neg.py     # 2 Negative Test Cases
```

---

## Test Suite Coverage (20 Test Cases)

| Operation | Test Case ID | Test Objective | Type |
|---|---|---|---|
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-01` | Accordion Navigation & Sidebar Verification | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-02` | Parent Master Creation (Genital Site, Lymph Node, etc.) | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-03` | Dependent Child Master Record Creation | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-04` | Flat Table Master Record Creation | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-05` | Inactive Master Record Creation | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-DWC-06` | Standalone Masters Creation (General, Systemic, etc.) | Positive |
| **CREATE** | `TC-CREATE-NEG-ONEXAM-DWC-01` | Mandatory Field Validation on Creation | Negative |
| **CREATE** | `TC-CREATE-NEG-ONEXAM-DWC-02` | Duplicate Record Creation Prevention | Negative |
| **READ** | `TC-READ-POS-ONEXAM-DWC-01` | Sidebar Navigation & Sub-master Filtering | Positive |
| **READ** | `TC-READ-POS-ONEXAM-DWC-02` | Grid Column Sorting & Data Accuracy | Positive |
| **READ** | `TC-READ-POS-ONEXAM-DWC-03` | Cross-Module Sync with Patient On-Exam Record | Positive |
| **READ** | `TC-READ-NEG-ONEXAM-DWC-01` | Clinic Isolation (DWC vs RAC Master Segregation) | Negative |
| **UPDATE** | `TC-UPD-POS-ONEXAM-DWC-01` | Edit Modal Pre-population & Text Update | Positive |
| **UPDATE** | `TC-UPD-POS-ONEXAM-DWC-02` | Clinical Grouping Modification & Active Toggle | Positive |
| **UPDATE** | `TC-UPD-POS-ONEXAM-DWC-03` | Dependent Child Record Update | Positive |
| **UPDATE** | `TC-UPD-NEG-ONEXAM-DWC-01` | Inactive Parent Filtering & Duplicate Block | Negative |
| **DELETE** | `TC-DEL-POS-ONEXAM-DWC-01` | Delete Dependent Child Records Without Affecting Parent | Positive |
| **DELETE** | `TC-DEL-POS-ONEXAM-DWC-02` | Delete Clinical Groups Master & Sync Verification | Positive |
| **DELETE** | `TC-DEL-NEG-ONEXAM-DWC-01` | Parent Linked Referential Check Block & Toast Warning | Negative |
| **DELETE** | `TC-DEL-NEG-ONEXAM-DWC-02` | Patient On-Exam Record Linked Referential Check | Negative |

---

## Execution Commands

### Integrated Regression Suite (All 20 Tests)
```bash
pytest master_management/dwc_clinic_masters/onexam_module/tests/ -v
```

### Individual Operation Suites
```bash
# CREATE Suite (8 tests)
pytest master_management/dwc_clinic_masters/onexam_module/tests/create/ -v

# READ Suite (4 tests)
pytest master_management/dwc_clinic_masters/onexam_module/tests/read/ -v

# UPDATE Suite (4 tests)
pytest master_management/dwc_clinic_masters/onexam_module/tests/update/ -v

# DELETE Suite (4 tests)
pytest master_management/dwc_clinic_masters/onexam_module/tests/delete/ -v
```
