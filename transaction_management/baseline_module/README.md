# Baseline Visit CRF Module (35 Cases: 25 Pos + 10 Neg)

Automated Playwright test suite for the **Baseline Visit CRF** transaction module of the Rasayu Clinical Management Platform.

---

## 📌 Architecture & Design Principles

1. **100% Zero Hardcoding**:
   - All test input payloads, boundary values, multi-row repeaters, chip selections, conditional fields, and assertions are dynamically loaded from the `CRUDtransaction-baseline` sheet in the uploaded test workbooks (`test_data/Rasayu_Test_Cases (4).xlsx` and `test_data/Rasayu_Test_Data (4).xlsx`).
2. **Dynamic Active & Editable Patient Resolution**:
   - Scans the patient directory dynamically to identify active, editable patients (with active Save baseline buttons and without View Only / deceased tags).
   - Once an active patient is verified, it is cached to prevent redundant directory searches, speeding up execution significantly.
3. **Clinical Sub-Tabs Covered**:
   - **Disease at Baseline**: Demographics, Allopathy Diagnosis (multi-row, staging, ICD), Comorbidities, Medications, Chemotherapy cycles, and Personal Details.
   - **Hetu Sevan**: Habits (conditional status, peg size, duration), Aahar (meals, irregular timings, food habits), Vihar (exercise, yoga, frequency), Veg Dharan (natural urges, lakshan), and Manas (psychological factors, activities).
   - **Physician & RAC Opinion**: Physician Opinion (specialist types, recommendations, patient choices, reasons) and RAC Management (approach, intent, objectives, treatment criteria).
4. **CI/CD Compatibility**:
   - Headless execution by default (`HEADLESS=true`).
   - Session storage state re-use (`.auth/session_storage_state.json`).
   - Isolated per-module FIFO screenshot capture (`baseline_module/screenshots/`).
   - HTML (`reports/pytest-report.html`) and JUnit XML (`reports/junit.xml`) reporting.
   - Positive test suites execute first, followed by negative validation test suites.

---

## 🧪 Test Case Coverage (35 Total Cases)

| Operation | Positive Test Cases | Negative Test Cases | Total |
|-----------|---------------------|---------------------|-------|
| **CREATE** | `TC-BASE-CREATE-POS-01` to `10` (10) | `TC-BASE-CREATE-NEG-01`, `02`, `03`, `05` (4) | **14** |
| **READ**   | `TC-BASE-READ-POS-01` to `06` (6) | `TC-BASE-READ-NEG-01`, `02` (2) | **8** |
| **UPDATE** | `TC-BASE-UPD-POS-01` to `06` (6) | `TC-BASE-UPD-NEG-01`, `02` (2) | **8** |
| **DELETE** | `TC-BASE-DEL-POS-01` to `03` (3) | `TC-BASE-DEL-NEG-01`, `02` (2) | **5** |
| **TOTAL**  | **25 Positive** | **10 Negative** | **35 Tests** |

---

## 🚀 Execution Commands

### 1. Run Complete Baseline Suite (Positive first, then Negative)
```powershell
pytest transaction_management/baseline_module/tests -m "positive"
pytest transaction_management/baseline_module/tests -m "negative"
```

### 2. Run Specific Operations
```powershell
# Create operations
pytest transaction_management/baseline_module/tests/create

# Read operations
pytest transaction_management/baseline_module/tests/read

# Update operations
pytest transaction_management/baseline_module/tests/update

# Delete operations
pytest transaction_management/baseline_module/tests/delete
```
