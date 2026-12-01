# Rasayu Clinical Management Portal - Automation Testing Framework

Enterprise-grade, human-engineered UI test automation framework built with **Python**, **Playwright**, and **pytest** for the **Rasayu Clinical Management Portal** (`https://rasayu-stg.corecotechnologies.com/`).

---

## 🏛️ Architecture & Directory Structure

The framework is organized into decoupled, modular packages adhering strictly to **PEP-8 naming standards**, **Zero Hardcoding**, and full portability across local workstations and CI/CD environments.

```
rasayu-automation-testing/
│
├── .github/
│   └── workflows/
│       └── ci.yml                            # GitHub Actions CI workflow (Headless execution & artifact uploads)
│
├── shared_tools/                             # Universal, 100% Generic Automation Core
│   ├── auth/                                 # Multi-role authentication & generic login page object
│   ├── base/                                 # BasePage with resilient Playwright actions & keyboard shortcuts
│   ├── components/                           # Reusable UI components (Admin navigation, clinic switcher, tables)
│   ├── data_loader/                          # Dynamic Excel test data reader & Pydantic data models
│   ├── popup/                                # Toast alerts, modal dialogs, and native summary popup
│   ├── reporter/                             # Enterprise HTML reporter with Coreco branding & KPI summary cards
│   └── utils/                                # Logging, environment configuration, & screenshot lifecycle management
│
├── test_data/                                # Excel Test Datasets (Single Source of Truth)
│   ├── Rasayu_Test_Cases.xlsx                # Standardized manual test case definitions
│   └── Rasayu_Test_Data.xlsx                 # Dynamic data sheets for all modules, clinics, and CRUD flows
│
├── transaction_management/                   # Clinical Transaction & Patient Care Modules (108 tests)
│   ├── baseline_module/                      # Baseline Visit Case Report Form (CRF) CRUD (35 tests)
│   │   ├── pages/                            # Decoupled Page Objects (Common, Disease, Hetu Sevan, Physician RAC)
│   │   ├── tests/                            # Pytest suites: create/, read/, update/, delete/ (Positive & Negative)
│   │   ├── baseline_data.py                  # Module data adapter reading 'CRUDtransaction-baseline'
│   │   └── README.md                         # Transaction baseline module documentation
│   │
│   ├── onexam_module/                        # On Examination Module CRUD (31 tests)
│   │   ├── pages/                            # Decoupled Page Objects (OnExamListPage, OnExamFormPage)
│   │   ├── tests/                            # Pytest suites: create/, read/, update/, delete/ (Positive & Negative)
│   │   ├── onexam_data.py                    # Module data adapter reading 'CRUDtransaction-OnExam'
│   │   └── README.md                         # Transaction on-examination module documentation
│   │
│   └── visit_module/                         # Visit & Intervisit Module CRUD (42 tests)
│       ├── pages/                            # FormExecutor & Visit/Intervisit Page Objects
│       ├── tests/                            # Pytest suites: create/, read/, update/, delete/ (Positive & Negative)
│       ├── visit_data.py                     # Module data adapter reading 'CRUDtransaction-visit'
│       └── README.md                         # Transaction visit module documentation
│
├── master_management/                        # Master Data Management Modules (237 tests across Clinics)
│   ├── conftest.py                           # Master management clinic switcher & admin navigation fixtures
│   │
│   ├── rac_clinic_masters/                   # Rasayu Ayurved Clinic (RAC) Masters (120 tests)
│   │   ├── conftest.py                       # RAC clinic-specific fixtures & setup
│   │   ├── baseline_module/                  # RAC Baseline Masters CRUD (73 tests)
│   │   │   ├── pages/                        # MasterBasePage, MasterCreatePage, Read/Update/Delete pages
│   │   │   ├── tests/                        # create/, read/, update/, delete/ test suites
│   │   │   ├── rac_baseline_data.py          # Data adapter reading 'CRUDmaster-rac-baseline'
│   │   │   └── README.md
│   │   ├── visit_module/                     # RAC Visit Masters CRUD (27 tests)
│   │   │   ├── pages/                        # VisitMasterPage
│   │   │   ├── tests/                        # create/, read/, update/, delete/ test suites
│   │   │   ├── rac_visit_data.py             # Data adapter reading 'CRUDmaster-rac-visit'
│   │   │   └── README.md
│   │   └── onexam_module/                    # RAC On Examination Masters CRUD (20 tests)
│   │       ├── pages/                        # RacOnExamBasePage, Create/Read/Update/Delete pages
│   │       ├── tests/                        # create/, read/, update/, delete/ test suites
│   │       ├── rac_onexam_data.py            # Data adapter reading 'CRUDmaster_rac_on_examination'
│   │       └── README.md
│   │
│   └── dwc_clinic_masters/                   # Doctor Wellness Clinic (DWC) Masters (117 tests)
│       ├── conftest.py                       # DWC clinic-specific fixtures & setup
│       ├── baseline_module/                  # DWC Baseline Masters CRUD (71 tests)
│       │   ├── pages/                        # DwcMasterBasePage, DwcBaselineMasterPage
│       │   ├── tests/                        # create/, read/, update/, delete/ test suites
│       │   ├── dwc_baseline_data.py          # Data adapter reading 'CRUDmaster-dwc-baseline'
│       │   └── README.md
│       ├── visit_module/                     # DWC Visit Masters CRUD (26 tests)
│       │   ├── pages/                        # DwcVisitMasterPage, DwcMasterBasePage
│       │   ├── tests/                        # create/, read/, update/, delete/ test suites
│       │   ├── dwc_visit_data.py             # Data adapter reading 'CRUDmaster-dwc-visit'
│       │   └── README.md
│       └── onexam_module/                    # DWC On Examination Masters CRUD (20 tests)
│           ├── pages/                        # DwcOnExamBasePage, Create/Read/Update/Delete pages
│           ├── tests/                        # create/, read/, update/, delete/ test suites
│           ├── dwc_onexam_data.py            # Data adapter reading 'CRUDmaster_dwc_on_examination'
│           └── README.md
│
├── conftest.py                               # Root pytest fixtures, session hooks, screenshot hooks
├── pytest.ini                                # Pytest configuration, markers, testpaths, and logging rules
├── pyrightconfig.json                        # Pyright / IDE path configuration
├── requirements.txt                          # Python dependencies
├── .env.example                              # Template for environment variables (NO secrets in Git)
└── .gitignore                                # Git ignore rules (.env, screenshots/, reports/, pycache)
```

---

## ⚡ Core Engineering Principles

1. **Zero Hardcoded Data**:
   - Authentication credentials strictly reside in local `.env` (never committed to version control).
   - All test payloads, patient identifiers, clinical options, dropdown targets, and boundary values are dynamically read from Excel (`test_data/Rasayu_Test_Data.xlsx`) through dedicated module data adapters.
2. **Headless Execution by Default**:
   - `pytest` runs in headless mode by default for high-speed local and CI/CD execution.
   - Use `--headed` flag whenever visual interaction or step-by-step debugging is required.
3. **Automated Evidence & Screenshot Lifecycle**:
   - Full-page screenshots are automatically captured upon completion of every test case.
   - Standardized naming convention based on official Test Case IDs (e.g. `TC-BASE-CREATE-POS-01.png`, `TC-CREATE-POS-ONEXAM-RAC-01.png`).
   - Saved to the `screenshots/` directory and embedded directly into the HTML test report.
   - **Vanish on Session Start**: The `screenshots/` directory is automatically wiped clean when starting a new test run.
   - **100-File FIFO Retention**: Retains at most 100 screenshots; older files are automatically purged based on modification time.
4. **Execution Summary & Report Popup**:
   - Generates an enterprise-branded HTML report (`reports/pytest-report.html`) complete with pass/fail KPIs, duration metrics, and embedded screenshots.
   - Displays a native desktop summary popup upon test completion allowing one-click launching of the HTML report (automatically skipped when `CI=1` or on headless Linux/Docker environments).
5. **Decoupled Architecture**:
   - `shared_tools/` contains zero medical terms or module-specific logic, allowing seamless scaling to any future clinic, module, or transaction workflow.

---

## 📊 Test Inventory & Coverage (345 Automated Test Cases)

| Clinic / Domain | Module | CRUD Operation | Tests | Scope & Key Features Covered |
| :--- | :--- | :---: | :---: | :--- |
| **Transaction Management** | Baseline Visit CRF | Full CRUD | **35** | Dynamic editable patient selection (deceased filter), Demographics, Allergies, Diagnosis, Comorbidities, Chief Complaints, Vitals, Hetu Sevan, Physician Opinion + Negative cases. |
| **Transaction Management** | On Examination Module | Full CRUD | **31** | Clinical sections (General, Vitals, Systemic, Ashtavidha Pariksha, etc.), converter modals, photo uploads, repeater rows, form draft/submit + Negative cases. |
| **Transaction Management** | Visit & Intervisit Module | Full CRUD | **42** | Follow-up visit and intervisit clinical workflows, dynamic form execution, save/update/delete validations + Negative cases. |
| **RAC Clinic Masters** | Baseline Module | Full CRUD | **73** | Marital Status, Consanguineous, Allergy Types, Disease Group/Type/Stage/Grading, Ayurvedic Nidan, Avastha, Avayava/Srotas/Dosha/Dhatu Vikriti, Therapy Response, Lineage, Obstetric History + Negative cases. |
| **RAC Clinic Masters** | Visit Module | Full CRUD | **27** | Follow-up visit clinical masters: Symptoms Type, Treatment Tolerability, Disease Progression, Adverse Drug Reactions, Compliance, Examination Findings + Negative cases. |
| **RAC Clinic Masters** | On Examination Module | Full CRUD | **20** | 22 On Examination sub-modules (BP Position, Vision Scale, Pulse, Ashtavidha Pariksha, Palpation, Percussion, Photo Site), sorting, clinic isolation, referential checks + Negative cases. |
| **DWC Clinic Masters** | Baseline Module | Full CRUD | **71** | Doctor Wellness Clinic baseline clinical masters, parent-child dependencies, status toggles, search/filtering + Negative cases. |
| **DWC Clinic Masters** | Visit Module | Full CRUD | **26** | Doctor Wellness Clinic follow-up visit masters: Vital Signs, Wellness Score, Routine Adherence, Dietary Logs, Session Feedback + Negative cases. |
| **DWC Clinic Masters** | On Examination Module | Full CRUD | **20** | 48 On Examination sub-modules (Vitals, Ashtavidha Pariksha, Clinical Groupings, Genital/Lymph Node/Palpation/Percussion), sorting, clinic isolation + Negative cases. |
| **Total Automated Suite** | | | **345** | **100% Automated Enterprise Test Catalog** |

---

## 🌿 Git Branching Strategy & Remote Repositories

The project repository ([himanshu-prakash-test/rasayu-automation-testing](https://github.com/himanshu-prakash-test/rasayu-automation-testing)) features dedicated feature branches for isolated review and zero-conflict integration:

| Branch Name | Clinic & Module | Test Scope | Remote Status |
| :--- | :--- | :---: | :--- |
| **`main`** | **Production Core** | **345 Tests** | ✅ Base integration branch |
| **`rac/baseline`** | RAC Clinic — Baseline Module | 73 Tests | ✅ Merged |
| **`rac/visit`** | RAC Clinic — Visit Module | 27 Tests | ✅ Merged |
| **`rac/onexam-master-crud`** | RAC Clinic — On Examination Module | 20 Tests | 🔄 PR targeting `main` |
| **`dwc/baseline`** | DWC Clinic — Baseline Module | 71 Tests | ✅ Merged |
| **`dwc/visit`** | DWC Clinic — Visit Module | 26 Tests | ✅ Merged |
| **`dwc/onexam-master-crud`** | DWC Clinic — On Examination Module | 20 Tests | 🔄 PR targeting `main` |
| **`feat/transaction-baseline-crud`** | Transaction Management — Baseline CRF | 35 Tests | ✅ Merged |
| **`feat/transaction-onexam-crud`** | Transaction Management — On Examination | 31 Tests | ✅ Merged |
| **`feat/transaction-visit-crud`** | Transaction Management — Visit & Intervisit | 42 Tests | ✅ Merged |

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ installed
- Google Chrome or Chromium browser

### 2. Environment Setup
```bash
# Clone the repository
git clone https://github.com/himanshu-prakash-test/rasayu-automation-testing.git
cd rasayu-automation-testing

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate   # On Windows: .\.venv\Scripts\Activate.ps1

# Install required dependencies
pip install -r requirements.txt

# Install Playwright browser binaries
playwright install chromium
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and fill in your portal credentials:
```bash
cp .env.example .env
```
Edit `.env`:
```ini
BASE_URL=https://rasayu-stg.corecotechnologies.com/
ADMIN_USERNAME=ADMIN
ADMIN_PASSWORD=YourSecurePasswordHere
HEADLESS=true
DEFAULT_CLINIC=RAC
```

---

## 💻 Test Execution Commands

### 1. Run the Entire Automation Suite (345 Tests)
```bash
# Run all tests in headless mode (default)
pytest

# Run all tests with visible browser window
pytest --headed

# Dry-run / test collection check without executing
pytest --collect-only -q
```

### 2. Run by Clinic / Domain
```bash
# Run all RAC Clinic Master tests (120 tests)
pytest master_management/rac_clinic_masters/

# Run all DWC Clinic Master tests (117 tests)
pytest master_management/dwc_clinic_masters/

# Run all Transaction Management tests (108 tests)
pytest transaction_management/
```

### 3. Run by Module
```bash
# Run RAC Baseline / Visit / On Examination Modules
pytest master_management/rac_clinic_masters/baseline_module/
pytest master_management/rac_clinic_masters/visit_module/
pytest master_management/rac_clinic_masters/onexam_module/

# Run DWC Baseline / Visit / On Examination Modules
pytest master_management/dwc_clinic_masters/baseline_module/
pytest master_management/dwc_clinic_masters/visit_module/
pytest master_management/dwc_clinic_masters/onexam_module/

# Run Transaction Baseline / On Examination / Visit Modules
pytest transaction_management/baseline_module/
pytest transaction_management/onexam_module/
pytest transaction_management/visit_module/
```

### 4. Run by CRUD Operation
```bash
# Run ONLY Create test suites across the framework
pytest -k "create"

# Run ONLY Read / Inspection test suites
pytest -k "read"

# Run ONLY Update / Modification test suites
pytest -k "upd or update"

# Run ONLY Delete / Deactivation test suites
pytest -k "del or delete"
```

### 5. Run by Test Category (Positive vs Negative)
```bash
# Run only Positive test scenarios
pytest -k "pos"

# Run only Negative / Boundary validation scenarios
pytest -k "neg"
```

### 6. Run a Single Specific Test Case by ID
```bash
# Example: Run RAC Master On-Exam Create Positive Test Case 01
pytest -k "TC-CREATE-POS-ONEXAM-RAC-01"

# Example: Run DWC Master On-Exam Create Positive Test Case 01
pytest -k "TC-CREATE-POS-ONEXAM-DWC-01"
```

---

## 📈 Reports & Test Artifacts

After execution, the following artifacts are generated automatically in the project root:

- **HTML Report**: `reports/pytest-report.html` (Complete with KPI cards, summary charts, stack traces, and embedded screenshots).
- **JUnit XML Report**: `reports/junit.xml` (For CI/CD test result parsing).
- **Screenshots**: `screenshots/*.png` (Full-page captures for all executed test cases).
- **Summary Popup**: Automatically appears on Windows/macOS desktop upon completion of test runs (suppressed when `CI=1`).
