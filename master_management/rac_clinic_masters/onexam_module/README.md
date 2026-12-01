# RAC Clinic Masters – On Examination Module Automation (CRUD Suite)

## Overview
This module automates the full end-to-end **CRUD** operations (**CREATE, READ, UPDATE, DELETE**) for the **On Examination Masters** under **Rasayu Ayurved Clinic (RAC)** on the Rasayu Clinical Portal (`https://rasayu-stg.corecotechnologies.com/masters`).

All test cases, scenarios, and test data are retrieved strictly and dynamically from the approved Excel workbooks without hardcoding:
- **Test Cases**: `test_data/Rasayu_Test_Cases.xlsx` → `CRUDmaster_rac_on_examination`
- **Test Data**: `test_data/Rasayu_Test_Data.xlsx` → `CRUDmaster_rac_on_examination`

---

## Architecture & Structure
```
master_management/rac_clinic_masters/onexam_module/
├── README.md
├── __init__.py
├── rac_onexam_data.py               # Excel dynamic data adapter for CRUD
├── pages/
│   ├── __init__.py
│   ├── rac_onexam_base_page.py      # Base POM for RAC On Examination
│   ├── rac_onexam_create_page.py    # Dedicated CREATE POM
│   ├── rac_onexam_read_page.py      # Dedicated READ POM
│   ├── rac_onexam_update_page.py    # Dedicated UPDATE POM
│   └── rac_onexam_delete_page.py    # Dedicated DELETE POM
└── tests/
    ├── __init__.py
    ├── conftest.py                  # Fixtures (create_page, read_page, update_page, delete_page)
    ├── create/
    │   ├── __init__.py
    │   ├── test_rac_onexam_create_pos.py  # 6 Positive Test Cases
    │   └── test_rac_onexam_create_neg.py  # 2 Negative Test Cases
    ├── read/
    │   ├── __init__.py
    │   ├── test_rac_onexam_read_pos.py    # 3 Positive Test Cases
    │   └── test_rac_onexam_read_neg.py    # 1 Negative Test Case
    ├── update/
    │   ├── __init__.py
    │   ├── test_rac_onexam_upd_pos.py     # 3 Positive Test Cases
    │   └── test_rac_onexam_upd_neg.py     # 1 Negative Test Case
    └── delete/
        ├── __init__.py
        ├── test_rac_onexam_del_pos.py     # 2 Positive Test Cases
        └── test_rac_onexam_del_neg.py     # 2 Negative Test Cases
```

---

## Test Suite Coverage (20 Test Cases)

| Operation | Test Case ID | Test Objective | Type |
|---|---|---|---|
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-01` | Verify Navigation & Expansion of ON EXAMINATION (22) Accordion under RAC Clinic Masters | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-02` | Create records across Vitals, Vision Scale & Pulse Masters (Mandatory & Optional Description) | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-03` | Create records across Ashtavidha Pariksha & Frequency Unit Masters (Mandatory & Optional Description) | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-04` | Create records across Systemic, Palpation Grade, Percussion & Photo Site Standalone Masters | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-05` | Create Dependent On Examination Child Records (Palpation Finding & Percussion Finding) | Positive |
| **CREATE** | `TC-CREATE-POS-ONEXAM-RAC-06` | Verify Inactive Parent Regions are Excluded from Dropdowns on Create | Positive |
| **CREATE** | `TC-CREATE-NEG-ONEXAM-RAC-01` | Validate Mandatory Fields on Dependent On Examination Masters | Negative |
| **CREATE** | `TC-CREATE-NEG-ONEXAM-RAC-02` | Block Duplicate & Case-Variant Master Names on Create across On Examination Masters | Negative |
| **READ** | `TC-READ-POS-ONEXAM-RAC-01` | Verify ON EXAMINATION (22) Accordion Toggle, Badge Count Accuracy & Sidebar Keyword Filtering | Positive |
| **READ** | `TC-READ-POS-ONEXAM-RAC-02` | Verify Ascending & Descending UI Sorting on Primary Name/Position Column and Status Column | Positive |
| **READ** | `TC-READ-POS-ONEXAM-RAC-03` | Verify Active RAC On Examination Masters Populate RAC Patient On Examination Dropdowns | Positive |
| **READ** | `TC-READ-NEG-ONEXAM-RAC-01` | Verify Clinic Isolation Between RAC ON EXAMINATION (22) and DWC ON EXAMINATION (48) | Negative |
| **UPDATE** | `TC-UPD-POS-ONEXAM-RAC-01` | Update Records across Vitals, Vision Scale, Ashtavidha, Frequency Unit & Palpation Grade Masters | Positive |
| **UPDATE** | `TC-UPD-POS-ONEXAM-RAC-02` | Update Parent Region Mapping & Finding Name on Dependent On Examination Masters | Positive |
| **UPDATE** | `TC-UPD-POS-ONEXAM-RAC-03` | Verify Inactive Parent Regions are Excluded from Edit Dropdown on Palpation Finding & Percussion Finding | Positive |
| **UPDATE** | `TC-UPD-NEG-ONEXAM-RAC-01` | Block Duplicate & Case-Variant Master Names on Update across On Examination Masters | Negative |
| **DELETE** | `TC-DEL-POS-ONEXAM-RAC-01` | Delete Dependent Child Records without Affecting Parent Regions | Positive |
| **DELETE** | `TC-DEL-POS-ONEXAM-RAC-02` | Delete Unused Records across Vision Scale, Frequency Unit, Palpation Grade & Photo Site Masters | Positive |
| **DELETE** | `TC-DEL-NEG-ONEXAM-RAC-01` | Block Deletion of Palpation Region or Percussion Region Parent Linked to Active Child Findings | Negative |
| **DELETE** | `TC-DEL-NEG-ONEXAM-RAC-02` | Block Deletion of On Examination Master Record Linked to RAC Patient On Examination Records | Negative |

---

## Execution Commands

### Integrated Regression Suite (All 20 Tests)
```bash
CI=1 pytest master_management/rac_clinic_masters/onexam_module/tests/ -v --tb=short
```

### Individual Operation Suites
```bash
# CREATE Suite (8 tests)
CI=1 pytest master_management/rac_clinic_masters/onexam_module/tests/create/ -v

# READ Suite (4 tests)
CI=1 pytest master_management/rac_clinic_masters/onexam_module/tests/read/ -v

# UPDATE Suite (4 tests)
CI=1 pytest master_management/rac_clinic_masters/onexam_module/tests/update/ -v

# DELETE Suite (4 tests)
CI=1 pytest master_management/rac_clinic_masters/onexam_module/tests/delete/ -v
```
