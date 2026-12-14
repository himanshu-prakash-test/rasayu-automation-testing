# On Examination Transaction Module

Automated End-to-End Playwright test suite for the **On Examination (OnExam)** transaction module of the Rasayu Clinical Management Platform.

---

## 📌 Architecture & Design Principles

1. **100% Zero Hardcoding**:
   - All test input payloads, boundary values, multi-row repeaters, expected calculations (BMI, Status, unit conversions), and assertions are loaded dynamically from the `CRUDtransaction-OnExam` sheet in the uploaded test workbooks (`test_data/Rasayu_Test_Cases (4).xlsx` and `test_data/Rasayu_Test_Data (4).xlsx`).
2. **Dynamic Patient Selection**:
   - Automatically navigates to an active, editable patient workspace (filtering out deceased or view-only patients) via `BaselinePage` and switches to the `/on-exam` clinical tab.
3. **14+ Comprehensive Clinical Sections Covered**:
   - Anthropometry (Weight measured, Weight told by patient, Height, `ft/in` converter, auto-calculated BMI & Status)
   - BP / PR Chart (Multi-row repeater with Date, Time, Systolic, Diastolic, Position, PR, Self-reported toggle, Remark, Add/Remove row)
   - Ayurvedic Parameters (Nadi, Pulse rhythm, Pulse quality, Pariksha, Mala, Mutra, Jivha, Kshudha, Trushna, Nidra)
   - Abdominal Examination / Girth (At, above, and below umbilicus)
   - Temperature (°F / °C, Site, Remark)
   - Cardio-Respiratory (Respiratory Rate, SpO₂ room air, PR, Remark)
   - Auscultation (Multi-row finding, Remark, Add/Remove row)
   - Palpation (Region, Finding, Gradation, Remark, Add/Remove row)
   - Percussion (Region, Finding, Remark, Add/Remove row)
   - Photo Documentation (Site, Date, image file upload, Description, Remark, Compare view, Add/Remove row)
4. **CI/CD Compatibility**:
   - Headless execution by default (`--headless` or `HEADLESS=true`).
   - Session storage caching (`.auth/session_storage_state.json`).
   - Isolated per-module FIFO screenshot capture (`onexam_module/screenshots/`).
   - Custom standalone HTML (`reports/pytest-report.html`) and JUnit XML (`reports/junit.xml`) reporting.
   - Positive test cases run first, followed by negative validation suites.

---

## 📂 Directory Structure

```
transaction_management/onexam_module/
├── onexam_data.py               # Dynamic Excel data adapter for 'CRUDtransaction-OnExam'
├── pages/
│   ├── __init__.py
│   ├── onexam_common_page.py    # OnExamListPage: table summary, search, year filter, visit navigation
│   └── onexam_form_page.py      # OnExamFormPage: all 14 clinical sections, inputs, repeaters, actions
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures (onexam_list_page, onexam_form_page)
│   ├── create/
│   │   ├── test_onexam_create_pos.py  # TC-POS-ONEXAM-01 to 05 (Positive Create)
│   │   └── test_onexam_create_neg.py  # TC-NEG-ONEXAM-01 to 05 (Negative Create)
│   ├── read/
│   │   ├── test_onexam_read_pos.py    # TC-POS-READ-ONEXAM-01 to 05 (Positive Read)
│   │   └── test_onexam_read_neg.py    # TC-NEG-READ-ONEXAM-01 to 02 (Negative Read)
│   ├── update/
│   │   ├── test_onexam_upd_pos.py     # TC-POS-UPD-ONEXAM-01 to 05 (Positive Update)
│   │   └── test_onexam_upd_neg.py     # TC-NEG-UPD-ONEXAM-01 to 04 (Negative Update)
│   └── delete/
│       ├── test_onexam_del_pos.py     # TC-POS-DEL-ONEXAM-01 to 03 (Positive Delete)
│       └── test_onexam_del_neg.py     # TC-NEG-DEL-ONEXAM-01 to 02 (Negative Delete)
└── README.md
```

---

## 🧪 Test Case Coverage (31 Total Cases)

| Operation | Positive Test Cases | Negative Test Cases | Total |
|-----------|---------------------|---------------------|-------|
| **CREATE** | `TC-POS-ONEXAM-01` to `05` (5) | `TC-NEG-ONEXAM-01` to `05` (5) | **10** |
| **READ**   | `TC-POS-READ-ONEXAM-01` to `05` (5) | `TC-NEG-READ-ONEXAM-01` to `02` (2) | **7** |
| **UPDATE** | `TC-POS-UPD-ONEXAM-01` to `05` (5) | `TC-NEG-UPD-ONEXAM-01` to `04` (4) | **9** |
| **DELETE** | `TC-POS-DEL-ONEXAM-01` to `03` (3) | `TC-NEG-DEL-ONEXAM-01` to `02` (2) | **5** |
| **TOTAL**  | **18 Positive** | **13 Negative** | **31 Tests** |

---

## 🚀 Execution Commands

### 1. Run Complete OnExam Test Suite (Positive first, then Negative)
```powershell
pytest -m "onexam and positive" transaction_management/onexam_module/tests
pytest -m "onexam and negative" transaction_management/onexam_module/tests
```

### 2. Run Specific CRUD Operations
```powershell
# Create operations
pytest transaction_management/onexam_module/tests/create

# Read operations
pytest transaction_management/onexam_module/tests/read

# Update operations
pytest transaction_management/onexam_module/tests/update

# Delete operations
pytest transaction_management/onexam_module/tests/delete
```

### 3. Verify Test Collection (Zero Hardcoded Failures)
```powershell
pytest transaction_management/onexam_module --collect-only -q --strict-markers -o addopts=""
```
