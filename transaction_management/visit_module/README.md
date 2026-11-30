# Clinical Visits Module (Full CRUD Coverage: 32 Tests across 26 Excel Test Cases)
Comprehensive end-to-end automation suite for Patient Clinical Visits and Intervisits in the Rasayu Electronic Medical Records (EMR) system.
Strictly adheres to the reference architecture established by `transaction_management/baseline_module`, implementing Page Object Model (POM), zero hardcoding, dynamic synchronization via `FormExecutor`, and strict role-based access control (RBAC).

---

## 🏛️ Architecture & Design Pattern

### 1. Page Object Model (POM)
- `pages/visit_common_page.py`: Patient workspace navigation, Clinical Ribbon tab switching (`[Visit]`, `[Intervisit]`, `[History]`), form entry (`/visits?action=add`), historical visit navigation, audit history jump, badge count verification, and save/delete toast assertions.
- `pages/visit_form_page.py`: Field locators and section controls for Visit Header, Allopathy Diagnosis repeater, Ayurvedic Diagnosis, Voice Notes, and Save/Cancel buttons.
- `pages/intervisit_page.py`: Field locators and actions for Intervisit sub-tab (`#visit_date`, `#mode_of_consultation_id`, `#consulted_by`, `#intervisit_reason_sr_physician_comment`, `Save intervisit`).
- `pages/form_executor.py`: Robust Ant Design dropdown engine (`select_ant_dropdown`) with exact/substring matchers, dropdown popup wait, scroll-into-view, and detached state handling.

### 2. Zero Hardcoding Dynamic Data Engine
- `visit_data.py`: Strictly reads test cases, inputs, transitions, and expected outcomes from sheet `CRUDtransaction-visit` across:
  - `test_data/Rasayu_Test_Cases.xlsx`
  - `test_data/Rasayu_Test_Data.xlsx`
- Dynamically extracts section payloads, field transitions, target patient IDs, and clear actions with zero hardcoded values.

### 3. Fixtures & Runner
- `tests/conftest.py`: Provides the session-scoped `authenticated_page` and test-scoped `visit_page` fixture.

---

## 📂 Directory Structure

```
transaction_management/visit_module/
├── __init__.py
├── README.md                                  # Complete clinical visits operations manual
├── visit_data.py                              # Dynamic Excel data parser (CRUDtransaction-visit)
├── pages/                                     # Page Object Model Layer
│   ├── __init__.py
│   ├── form_executor.py                       # Ant Design dropdown & synchronization engine
│   ├── intervisit_page.py                     # Intervisit form locators & controls
│   ├── visit_common_page.py                   # Patient workspace, Clinical Ribbon, table & audit
│   └── visit_form_page.py                     # Clinical Visit form, repeater rows & actions
└── tests/                                     # Test Suites (32 Tests across 26 Excel Test IDs)
    ├── __init__.py
    ├── conftest.py                            # Module fixtures & runner configuration
    ├── create/                                # CREATE Operations (12 Tests: 6 Pos + 6 Neg)
    │   ├── __init__.py
    │   ├── test_visit_create_pos.py           # POS-01 to POS-06: Visit, Intervisit, Repeaters, Shortcuts
    │   └── test_visit_create_neg.py           # NEG-01 to NEG-06: Mandatory, Future dates, Durations, API 500
    ├── read/                                  # READ Operations (8 Tests: 5 Pos + 3 Neg)
    │   ├── __init__.py
    │   ├── test_visit_read_pos.py             # POS-01 to POS-05: Ribbon, Badges, Table columns, Masters, Audit
    │   └── test_visit_read_neg.py             # NEG-01 to NEG-03: Empty states, Unsaved guards, RBAC / Isolation
    ├── update/                                # UPDATE Operations (6 Tests: 3 Pos + 3 Neg)
    │   ├── __init__.py
    │   ├── test_visit_upd_pos.py              # POS-01 to POS-03: Full edit, Cascading resets, Intervisit edit
    │   └── test_visit_upd_neg.py              # NEG-01 to NEG-03: Mandatory clears, Cancel/Discard, API 500
    └── delete/                                # DELETE Operations (6 Tests: 3 Pos + 3 Neg)
        ├── __init__.py
        ├── test_visit_del_pos.py              # POS-01 to POS-03: Repeater row removal, Immutability guards
        └── test_visit_del_neg.py              # NEG-01 to NEG-03: Revert/Esc, Referential integrity, RBAC DELETE
```

---

## 🚀 Execution Commands

### Individual Operation Test Suites
```bash
# CREATE Suite (12 Tests: 6 Positive + 6 Negative)
CI=1 pytest transaction_management/visit_module/tests/create/ -v

# READ Suite (8 Tests: 5 Positive + 3 Negative)
CI=1 pytest transaction_management/visit_module/tests/read/ -v

# UPDATE Suite (6 Tests: 3 Positive + 3 Negative)
CI=1 pytest transaction_management/visit_module/tests/update/ -v

# DELETE Suite (6 Tests: 3 Positive + 3 Negative)
CI=1 pytest transaction_management/visit_module/tests/delete/ -v
```

### Full Module Regression Suite (All 4 Operations)
```bash
CI=1 pytest transaction_management/visit_module/tests/ -v
```
