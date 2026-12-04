# Rasayu Clinical Management Portal — Automation Testing Framework

Enterprise-grade, modular end-to-end UI test automation framework built with **Python**, **Playwright**, and **pytest** for the **Rasayu Clinical Management Portal**.

- **Main Clinical Portal (`MAIN_APP_URL`)**: `https://rasayu-stg.corecotechnologies.com/`
- **Admin & SSO Portal (`BASE_URL`)**: `http://54.169.232.62/admin/`
- **Repository**: [himanshu-prakash-test/rasayu-automation-testing](https://github.com/himanshu-prakash-test/rasayu-automation-testing)
- **Automated Test Coverage**: **386 End-to-End Test Cases** across **10 Modules** (278 Master Management + 108 Transaction Management)

---

## 📑 Table of Contents

1. [Frameworks, Libraries & Tooling](#-frameworks-libraries--tooling)
2. [Automation Execution Flow & Architecture](#-automation-execution-flow--architecture)
3. [Team Contributions — Branch-Wise Breakdown](#-team-contributions--branch-wise-breakdown)
4. [Detailed Repository Structure](#-detailed-repository-structure)
5. [Test Inventory & Excel Mapping (345 Tests)](#-test-inventory--excel-mapping-345-tests)
6. [Quick Start & Environment Setup](#-quick-start--environment-setup)
7. [Test Execution Guide (CLI Commands)](#-test-execution-guide-cli-commands)
8. [CI/CD Pipeline, Reports & Evidence](#-cicd-pipeline-reports--evidence)
9. [Git Branching & Pull Request Workflow](#-git-branching--pull-request-workflow)

---

## 🛠️ Frameworks, Libraries & Tooling

All dependencies and runner plugins are configured in [`requirements.txt`](./requirements.txt), [`pytest.ini`](./pytest.ini), and [`conftest.py`](./conftest.py).

| Category | Framework / Library | Version / Config | Role in Framework |
| :--- | :--- | :--- | :--- |
| **Browser Engine** | **Playwright** & **`pytest-playwright`** | `playwright>=1.50.0`, `pytest-playwright>=0.5.0` | Drives Chromium (default headless; `--headed` supported) with auto-waiting locators, web-first `expect()` assertions, and isolated `BrowserContext` per test. |
| **Test Runner** | **pytest** | `pytest>=8.0.0` | Test discovery (`test_*.py`, `Test*`, `test_*`), fixture scoping (`session` & `function`), custom markers (`positive`, `negative`, `rac`, `dwc`, `baseline`, `visit`, `intervisit`, `onexam`, `icu`, `create`, `read`, `update`, `delete`), and lifecycle hooks. |
| **Retry Mechanism** | **pytest-rerunfailures** | `pytest-rerunfailures>=14.0` | Configured via `addopts` (`--reruns 1 --reruns-delay 2`) in `pytest.ini` to mitigate transient network/UI timing flakiness without masking deterministic bugs. |
| **Data-Driven Engine** | **OpenPyXL** + Python `@dataclass` | `openpyxl>=3.1.2` | Dynamically parses `test_data/Rasayu_Test_Cases.xlsx` & `test_data/Rasayu_Test_Data.xlsx` via `@lru_cache` readers and universal pipe/newline payload tokenizers (`parse_payload`), achieving **100% Zero Hardcoding**. |
| **Configuration & Secrets** | **python-dotenv** + Frozen `@dataclass` | `python-dotenv>=1.0.0` | Loads `.env` credentials (`ADMIN_USERNAME`, `ADMIN_PASSWORD`), URLs, clinic defaults, and optional patient overrides cleanly in `shared_tools/utils/env_config.py`. |
| **HTML & CI Reporting** | **`pytest-html`** + Custom **`PytestReporterPlugin`** + JUnit XML | `pytest-html>=4.0.0` | Produces `reports/pytest-report.html`, JUnit XML (`reports/junit.xml`), and Coreco-branded dashboards (`reports/rasayu_clinical_report_*.html`) with KPI cards, stack traces, and embedded screenshots. |
| **API / HTTP Utilities** | **Requests** | `requests>=2.31.0` | Lightweight HTTP client support for helper utilities and environment/API checks. |
| **Desktop Notification** | **Tkinter (Python stdlib)** | `shared_tools/popup/summary_popup.py` | Displays an interactive end-of-run summary dialog on Windows/macOS workstations with a one-click report launcher (automatically bypassed when `GITHUB_ACTIONS=true` or headless Linux without `DISPLAY`). |
| **CI/CD Automation** | **Jenkins & GitHub Actions** | `Jenkinsfile` & `.github/workflows/clinical_automation_ci.yml` | Parameterized Jenkins pipeline (`TARGET_SUITE`, `PYTEST_MARKER`, `RUN_LIVE_E2E`, JUnit & artifact archiving) alongside GitHub Actions headless Chromium CI. |

---

## 🔄 Automation Execution Flow & Architecture

The framework enforces strict separation of concerns between **generic infrastructure (`shared_tools/`)**, **single-source-of-truth Excel datasets (`test_data/`)**, **module data adapters (`*_data.py`)**, **Page Object Models (`pages/`)**, and **CRUD test suites (`tests/`)**.

```mermaid
flowchart TD
    A["1. pytest Startup\nconftest.py + pytest.ini"] --> B["2. Env & Path Bootstrap\nshared_tools/utils/env_config.py (.env)"]
    B --> C["3. Per-Module Screenshot Hygiene\nClear only collected modules' screenshots/\n(safe for parallel execution)"]
    C --> D["4. Execution Ordering Hook\nPositive Suites First -> Negative Suites Second\n(pytest_collection_modifyitems)"]
    D --> E["5. Dynamic Excel Data Loading\nshared_tools/data_loader/excel_reader.py\nRasayu_Test_Data.xlsx & Rasayu_Test_Cases.xlsx"]
    E --> F["6. Session SSO Pre-Auth\nLoginPage (/admin/ -> #grp-sso-trigger)\nCache .auth/session_storage_state.json (2h TTL)"]
    F --> G["7. Isolated Function Context\nHydrate BrowserContext -> authenticated_page\nSwitch Clinic (RAC/DWC) or Dynamic Editable Patient"]
    G --> H["8. Page Object Execution & Assertions\nBasePage actions + CRUD tests (create/read/update/delete)"]
    H --> I["9. Per-Test Hook (pytest_runtest_makereport)\nCapture Full-Page Screenshot (100 FIFO cap)\nRecord outcome in PytestReporterPlugin"]
    I --> J["10. Session Summary & Reports\nreports/pytest-report.html + reports/junit.xml\nDesktop Summary Popup (skipped in CI)"]
```

### Step-by-Step Lifecycle Breakdown

1. **Path & Environment Bootstrapping ([`conftest.py`](./conftest.py), [`shared_tools/utils/env_config.py`](./shared_tools/utils/env_config.py))**:
   - Registers project root, `shared_tools/`, `test_data/`, `master_management/`, and `transaction_management/` on `sys.path`.
   - Loads `.env` into an immutable `EnvironmentConfig` singleton (`config`) validating required credentials (`ADMIN_USERNAME`, `ADMIN_PASSWORD`).
2. **Per-Module Screenshot Hygiene (`clear_module_screenshots_folders` & [`screenshot_manager.py`](./shared_tools/utils/screenshot_manager.py))**:
   - Dynamically resolves `<module>/screenshots/` per test module (e.g., `icu_module/screenshots/`, `baseline_module/screenshots/`) and clears only the folders of modules collected in the current run — preventing screenshot mixing or overwriting during parallel module execution.
3. **Positive-First Test Scheduling (`pytest_collection_modifyitems`)**:
   - Sorts all collected tests so **positive functional scenarios run before negative/boundary scenarios**, establishing clean baseline state upfront while keeping negative error assertions accurate.
4. **Dynamic Excel Resolution ([`excel_reader.py`](./shared_tools/data_loader/excel_reader.py))**:
   - Discovers `Rasayu_Test_Data.xlsx` and `Rasayu_Test_Cases.xlsx` dynamically in `test_data/`.
   - Resolves `[FROM_ENV:ADMIN_USERNAME]` / `[FROM_ENV:ADMIN_PASSWORD]` tokens, parses nested key-value payloads, date ranges, and arrow mappings without any hardcoded test data.
5. **SSO Session Pre-Authentication & Caching (`session_storage_state` & `authenticated_page`)**:
   - Logs in once per session via [`LoginPage`](./shared_tools/auth/login_page.py): opens Django Grappelli `/admin/`, authenticates, triggers the `#grp-sso-trigger` SSO token exchange into the main React clinical portal (`MAIN_APP_URL`), and stores `.auth/session_storage_state.json` (valid for 2 hours; can be disabled with `DISABLE_AUTH_CACHE=1`).
   - Subsequent tests hydrate their isolated `BrowserContext` directly from storage state in `< 1s`, with automatic full re-login fallback if a token expires.
6. **Clinic Switching & Dynamic Patient Filtering**:
   - **Master Management** ([`master_management/conftest.py`](./master_management/conftest.py)): Provides `rac_clinic_switcher` and `dwc_clinic_switcher` fixtures before executing master CRUD operations.
   - **Transaction Management**: Uses [`patient_search.py`](./transaction_management/baseline_module/pages/patient_search.py) and list filters to dynamically locate **active editable patients** (automatically skipping deceased / view-only patient records).
7. **Page Object Execution**:
   - All Page Objects inherit from [`BasePage`](./shared_tools/base/base_page.py) (`navigate_to`, `safe_click`, `safe_fill`, `safe_select`, `select_grappelli_autocomplete`, visibility checks) and leverage shared handlers in `shared_tools/popup/` (`ToastHandler`, `ModalDialogHandler`, `ConfirmationPopup`).
8. **Evidence & Reporting (`pytest_runtest_makereport` & `pytest_terminal_summary`)**:
   - Captures screenshots named by official Test Case ID (`<module>/screenshots/<TC-ID>.png`, capped at 100 files FIFO per module) on `PASS`, `FAIL`, and `SKIPPED`.
   - Emits `reports/pytest-report.html`, `reports/junit.xml`, and `reports/rasayu_clinical_report_*.html`, then opens the interactive summary popup locally (disabled cleanly in CI).

---

## 👥 Team Contributions — Branch-Wise Breakdown

Development followed a modular **Feature Branch & Pull Request** model so each contributor built and maintained independent domains with zero merge conflicts.

### Summary by Contributor

| Contributor | GitHub Handle(s) | Primary Ownership Areas | Total Merged PRs | Tests Delivered |
| :--- | :--- | :--- | :---: | :---: |
| **Himanshu Raj Prakash** | `himanshu-prakash-test` / `himanshuprakash-cyber` | Core Framework (`shared_tools/`), CI/CD, Auth Cache & Runner Ordering, Transaction Baseline & OnExam Modules, RAC Baseline Masters, RAC & DWC Visit Masters, Repo Hygiene | **8 PRs** (`#1`–`#8`) | **192 Tests** + Core Architecture |
| **Mrugank Kapse** | `MrugankKapse-test` | Transaction Visit & Intervisit Module, DWC Baseline Masters, RAC & DWC OnExam Masters, `.env.example` overrides, `CustomLogger` & Core Test Data Standardization | **4 PRs** (`#9`–`#12`) + Core Commits | **153 Tests** + Core Refactors |

---

### Detailed Branch-Wise Contribution Matrix

| Branch Name | Contributor | Pull Request(s) | Latest Commit | Scope & Detailed Contributions | Tests | Status |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **`shared/tools`** & **`refactor/standardize-shared-tools-and-ci`** | **Himanshu** | [PR #1](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/1) | `c3c5c3e` / `50fed3d` | Built universal `shared_tools/` package (`BasePage`, `LoginPage` + SSO exchange, `ExcelReader`, `EnvConfig`, `ScreenshotManager`, HTML reporter, toast/modal/summary popups), standardized PEP-8 packages, added GitHub Actions CI (`clinical_automation_ci.yml`), added session auth storage state (`e09a191`) & positive-first execution hook (`8ce4462`). | Core Infra | ✅ Merged |
| **`transacation/baseline`** & **`feat/transaction-baseline-crud`** | **Himanshu** | [PR #2](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/2), [PR #3](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/3) | `3f6137b` | Implemented Transaction **Baseline Visit CRF** full CRUD (`baseline_common_page.py`, `disease_baseline_page.py`, `hetu_sevan_page.py`, `physician_rac_page.py`, `patient_search.py`, `subtabs.py`, `baseline_data.py`). Added dynamic patient discovery that automatically skips view-only/deceased records (`a962157`) and aligned 1:1 with `CRUDtransaction-baseline`. | **35 Tests** | ✅ Merged |
| **`feat/transaction-onexam-crud`** | **Himanshu** | [PR #4](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/4) | `7e5c321` | Built Transaction **On Examination** module from scratch (`onexam_common_page.py`, `onexam_form_page.py`, `onexam_data.py`) covering 14 clinical sections, unit converters, photo uploads, repeaters, and 8 positive/negative CRUD suites (`CRUDtransaction-OnExam`). Normalized package casing (`onexam_module`). | **31 Tests** | ✅ Merged |
| **`feat/transaction-visit-crud`** | **Mrugank** | [PR #10](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/10) | `582c5c3` | Built Transaction **Visit & Intervisit** module (`form_executor.py`, `visit_common_page.py`, `visit_form_page.py`, `intervisit_page.py`, `visit_data.py`) with 12 test suites across create/read/update/delete for follow-up visits and intervisits (`CRUDtransaction-visit`). | **42 Tests** | ✅ Merged |
| **`rac/baseline`** | **Himanshu** | [PR #5](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/5) | `7c36e65` | Implemented **RAC Clinic Baseline Masters** (`master_base_page.py`, `master_create_page.py`, `master_read_page.py`, `master_update_page.py`, `master_delete_page.py`, `rac_baseline_master_page.py`, `rac_baseline_data.py`) and aligned 73 positive/negative CRUD cases to `CRUDmaster-rac-baseline`. | **73 Tests** | ✅ Merged |
| **`rac/visit`** | **Himanshu** | [PR #6](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/6) | `2a7cee6` | Implemented **RAC Clinic Visit Masters** (`visit_master_page.py`, `rac_visit_data.py`) across 8 positive/negative CRUD test suites mapped to `CRUDmaster-rac-visit`. | **27 Tests** | ✅ Merged |
| **`rac/onexam-master-crud`** | **Mrugank** | [PR #12](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/12) | `ef9846d` | Implemented **RAC Clinic On Examination Masters** (`rac_onexam_base_page.py`, Create/Read/Update/Delete pages, `rac_onexam_data.py`) across 22 clinical sub-modules (`CRUDmaster_rac_on_examination`), fixed baseline page imports, and updated repo README. | **20 Tests** | ✅ Merged |
| **`dwc/baseline`** | **Mrugank** | [PR #9](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/9) | `faf4547` | Implemented **DWC Clinic Baseline Masters** (`dwc_master_base_page.py`, `dwc_create_page.py`, `dwc_read_page.py`, `dwc_update_page.py`, `dwc_delete_page.py`, `dwc_baseline_data.py`) with 71 full CRUD positive/negative test cases mapped to `CRUDmaster_dwc_baseline`. | **71 Tests** | ✅ Merged |
| **`dwc/visit`** | **Himanshu** | [PR #7](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/7) | `c1ada3b` | Implemented **DWC Clinic Visit Masters** (`dwc_visit_master_page.py`, `dwc_master_base_page.py`, `dwc_visit_data.py`), normalized `TC-DWC-VISIT-` IDs across 26 tests mapped to `CRUDmaster-dwc-visit`, and decoupled visit base page dependencies. | **26 Tests** | ✅ Merged |
| **`dwc/onexam-master-crud`** | **Mrugank** | [PR #11](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/11) | `3d8946f` | Implemented **DWC Clinic On Examination Masters** (`dwc_onexam_base_page.py`, Create/Read/Update/Delete pages, `dwc_onexam_data.py`) covering 48 sub-modules mapped to `CRUDmaster_dwc_on_examination`. | **20 Tests** | ✅ Merged |
| **`refactor/repo-cleanup`** | **Himanshu** | [PR #8](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/8) | `b674d03` | Pruned empty scaffold directories and legacy workbooks, consolidated documentation across modules. | Repo Cleanup | ✅ Merged |
| **Core Updates on `main`** | **Mrugank** | Direct core commits (`f79edcf`, `1403c1e`) | `1403c1e` | Added optional patient ID/name overrides in `.env.example`, standardized `Rasayu_Test_Cases.xlsx` & `Rasayu_Test_Data.xlsx`, added `debug()`/`warning()` to `CustomLogger`, added `intervisit` pytest marker, and hardened `LoginPage` already-authenticated check. | Core Refactors | ✅ On `main` |
| **`rac/icu-master-crud`** | **Himanshu** | Pending PR | Current | Built **RAC Clinic ICU Masters** (`rac_icu_base_page.py`, Create/Read/Update/Delete pages, `rac_icu_data.py`) across 20 ICU sub-modules (`CRUDmaster-icu-rac`) + root `Jenkinsfile` CI/CD alignment. | **41 Tests** | 🚀 Active Branch |
| **`main`** | **Both** | All (`#1`–`#14`) | `6015bfa` | Production-ready integration branch with green CI checks and unified tooling. | **386 Tests** | ✅ Active Base |

---

## 📂 Detailed Repository Structure

Complete file-by-file directory layout of the repository:

```text
rasayu-automation-testing/
│
├── .github/
│   └── workflows/
│       └── clinical_automation_ci.yml            # GitHub Actions CI/CD workflow (Headless Chromium, manual dispatch, artifact upload)
│
├── shared_tools/                                 # Universal, Zero-Medical-Logic Framework Core
│   ├── __init__.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── login_page.py                         # LoginPage: Django Grappelli login & #grp-sso-trigger SSO token exchange
│   ├── base/
│   │   ├── __init__.py
│   │   └── base_page.py                          # BasePage: safe_click, safe_fill, safe_select, Grappelli autocomplete, waits
│   ├── components/
│   │   ├── __init__.py
│   │   └── navigation_menu.py                    # NavigationMenu: Django Admin home, module routing, breadcrumb assertions
│   ├── data_loader/
│   │   ├── __init__.py
│   │   ├── data_models.py                        # @dataclass models: TestDataRecord & TestCaseRecord
│   │   └── excel_reader.py                       # Excel loader, @lru_cache lookup, dynamic file resolver & parse_payload()
│   ├── popup/
│   │   ├── __init__.py
│   │   ├── confirmation_popup.py                 # Delete / confirmation modal assertions & confirm/cancel actions
│   │   ├── modal_handler.py                      # Generic modal open/close/visibility helpers
│   │   ├── summary_popup.py                      # Post-run native Tkinter summary popup (auto-disabled in CI)
│   │   └── toast_handler.py                      # Toast success/error banner validation utilities
│   ├── reporter/
│   │   ├── README.md                             # HTML Reporter usage documentation
│   │   ├── __init__.py
│   │   ├── assets/
│   │   │   └── coreco_logo.png                   # Coreco branding asset embedded in HTML reports
│   │   ├── hooks.py                              # Pytest hook adapters extracting TC IDs, module names, & failure traces
│   │   ├── html_reporter.py                      # Core PytestReporterPlugin / PlaywrightHTMLReporter engine
│   │   ├── models.py                             # TestCaseResult & Summary data models
│   │   └── template.py                           # Enterprise HTML report template with KPI summary cards
│   └── utils/
│       ├── __init__.py
│       ├── env_config.py                         # Frozen EnvironmentConfig dataclass loading .env settings
│       ├── logger.py                             # CustomLogger (info, debug, warning, error)
│       └── screenshot_manager.py                 # Session screenshot reset, TC-ID naming, & 100-file FIFO retention
│
├── test_data/                                    # Single Source of Truth Excel Workbooks (9 Sheets Each)
│   ├── Rasayu_Test_Cases.xlsx                    # Standardized manual test case steps, preconditions & expected results
│   └── Rasayu_Test_Data.xlsx                     # Dynamic test datasets, payloads & validation strings across all modules
│
├── transaction_management/                       # Patient Clinical Transaction Modules (108 Tests)
│   ├── __init__.py
│   ├── conftest.py                               # patient_directory fixture routing authenticated users to /patients
│   │
│   ├── baseline_module/                          # Baseline Visit CRF CRUD (35 Tests — Himanshu)
│   │   ├── __init__.py
│   │   ├── README.md
│   │   ├── baseline_data.py                      # Reads 'CRUDtransaction-baseline' sheet dynamically
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── baseline_common_page.py           # Unified facade combining all Baseline Visit sections
│   │   │   ├── baseline_page.py                  # Core workspace opener, save/submit & tab controls
│   │   │   ├── disease_baseline_page.py          # Disease, Allergies, Comorbidities, Chemo, Staging sections
│   │   │   ├── hetu_sevan_page.py                # Ayurvedic Hetu Sevan section interactions
│   │   │   ├── patient_search.py                 # Dynamic active/editable patient lookup (skips deceased/view-only)
│   │   │   ├── physician_rac_page.py             # Physician / RAC Opinion section interactions
│   │   │   └── subtabs.py                        # Baseline subtab & repeater helpers
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── conftest.py                       # baseline_page fixture
│   │       ├── create/
│   │       │   ├── test_baseline_create_pos.py   # 10 Positive Create tests
│   │       │   └── test_baseline_create_neg.py   # 4 Negative Create tests
│   │       ├── read/
│   │       │   ├── test_baseline_read_pos.py     # 6 Positive Read tests
│   │       │   └── test_baseline_read_neg.py     # 2 Negative Read tests
│   │       ├── update/
│   │       │   ├── __init__.py
│   │       │   ├── test_baseline_upd_pos.py      # 6 Positive Update tests
│   │       │   └── test_baseline_upd_neg.py      # 2 Negative Update tests
│   │       └── delete/
│   │           ├── test_baseline_del_pos.py      # 3 Positive Delete tests
│   │           └── test_baseline_del_neg.py      # 2 Negative Delete tests
│   │
│   ├── onexam_module/                            # On Examination Transaction CRUD (31 Tests — Himanshu)
│   │   ├── __init__.py
│   │   ├── README.md
│   │   ├── onexam_data.py                        # Reads 'CRUDtransaction-OnExam' sheet dynamically
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── onexam_common_page.py             # OnExamListPage (patient navigation, search, pagination, history)
│   │   │   └── onexam_form_page.py               # OnExamFormPage (14 sections, converters, photo uploads, repeaters)
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── conftest.py                       # onexam_list_page & onexam_form_page fixtures
│   │       ├── create/
│   │       │   ├── test_onexam_create_pos.py     # 5 Positive Create tests
│   │       │   └── test_onexam_create_neg.py     # 5 Negative Create tests
│   │       ├── read/
│   │       │   ├── test_onexam_read_pos.py       # 5 Positive Read tests
│   │       │   └── test_onexam_read_neg.py       # 2 Negative Read tests
│   │       ├── update/
│   │       │   ├── test_onexam_upd_pos.py        # 5 Positive Update tests
│   │       │   └── test_onexam_upd_neg.py        # 4 Negative Update tests
│   │       └── delete/
│   │           ├── test_onexam_del_pos.py        # 3 Positive Delete tests
│   │           └── test_onexam_del_neg.py        # 2 Negative Delete tests
│   │
│   └── visit_module/                             # Visit & Intervisit Transaction CRUD (42 Tests — Mrugank)
│       ├── __init__.py
│       ├── README.md
│       ├── visit_data.py                         # Reads 'CRUDtransaction-visit' sheet dynamically
│       ├── pages/
│       │   ├── __init__.py
│       │   ├── form_executor.py                  # Generic clinical section & repeater form execution engine
│       │   ├── intervisit_page.py                # Intervisit workflow interactions
│       │   ├── visit_common_page.py              # Visit list, patient routing, & navigation
│       │   └── visit_form_page.py                # Follow-up Visit form page interactions
│       └── tests/
│           ├── __init__.py
│           ├── conftest.py
│           ├── create/
│           │   ├── __init__.py
│           │   ├── test_visit_create_pos.py
│           │   ├── test_visit_create_neg.py
│           │   ├── test_intervisit_create_pos.py
│           │   └── test_intervisit_create_neg.py
│           ├── read/
│           │   ├── __init__.py
│           │   ├── test_visit_read_pos.py
│           │   ├── test_visit_read_neg.py
│           │   └── test_intervisit_read_pos.py
│           ├── update/
│           │   ├── __init__.py
│           │   ├── test_visit_upd_pos.py
│           │   ├── test_visit_upd_neg.py
│           │   ├── test_intervisit_upd_pos.py
│           │   └── test_intervisit_upd_neg.py
│           └── delete/
│               ├── __init__.py
│               ├── test_visit_del_pos.py
│               └── test_visit_del_neg.py
│
├── master_management/                            # Master Data Configuration Modules (278 Tests)
│   ├── __init__.py
│   ├── conftest.py                               # rac_clinic_switcher & dwc_clinic_switcher fixtures
│   │
│   ├── rac_clinic_masters/                       # Rasayu Ayurved Clinic (RAC) Masters (161 Tests)
│   │   ├── __init__.py
│   │   ├── conftest.py                           # RAC clinic navigation & authenticated setup
│   │   │
│   │   ├── icu_module/                           # RAC ICU Masters CRUD (41 Tests — Himanshu)
│   │   │   ├── __init__.py
│   │   │   ├── README.md
│   │   │   ├── rac_icu_data.py                   # Reads 'CRUDmaster-icu-rac'
│   │   │   ├── pages/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── rac_icu_base_page.py
│   │   │   │   ├── rac_icu_create_page.py
│   │   │   │   ├── rac_icu_read_page.py
│   │   │   │   ├── rac_icu_update_page.py
│   │   │   │   └── rac_icu_delete_page.py
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   ├── baseline_module/                      # RAC Baseline Masters CRUD (73 Tests — Himanshu)
│   │   │   ├── __init__.py
│   │   │   ├── README.md
│   │   │   ├── rac_baseline_data.py              # Reads 'CRUDmaster-rac-baseline'
│   │   │   ├── pages/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── master_base_page.py           # Common RAC master accordion, search & modal base
│   │   │   │   ├── master_create_page.py
│   │   │   │   ├── master_read_page.py
│   │   │   │   ├── master_update_page.py
│   │   │   │   ├── master_delete_page.py
│   │   │   │   └── rac_baseline_master_page.py   # Facade combining all RAC Baseline master operations
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   ├── visit_module/                         # RAC Visit Masters CRUD (27 Tests — Himanshu)
│   │   │   ├── README.md
│   │   │   ├── rac_visit_data.py                 # Reads 'CRUDmaster-rac-visit'
│   │   │   ├── pages/
│   │   │   │   ├── __init__.py
│   │   │   │   └── visit_master_page.py
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   └── onexam_module/                        # RAC On Examination Masters CRUD (20 Tests — Mrugank)
│   │       ├── __init__.py
│   │       ├── README.md
│   │       ├── rac_onexam_data.py                # Reads 'CRUDmaster_rac_on_examination'
│   │       ├── pages/
│   │       │   ├── __init__.py
│   │       │   ├── rac_onexam_base_page.py
│   │       │   ├── rac_onexam_create_page.py
│   │       │   ├── rac_onexam_read_page.py
│   │       │   ├── rac_onexam_update_page.py
│   │       │   └── rac_onexam_delete_page.py
│   │       └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │
│   └── dwc_clinic_masters/                       # Doctor Wellness Clinic (DWC) Masters (117 Tests)
│       ├── __init__.py
│       ├── README.md
│       ├── conftest.py                           # DWC clinic navigation & authenticated setup
│       │
│       ├── baseline_module/                      # DWC Baseline Masters CRUD (71 Tests — Mrugank)
│       │   ├── __init__.py
│       │   ├── README.md
│       │   ├── dwc_baseline_data.py              # Reads 'CRUDmaster_dwc_baseline'
│       │   ├── pages/
│       │   │   ├── __init__.py
│       │   │   ├── dwc_master_base_page.py
│       │   │   ├── dwc_create_page.py
│       │   │   ├── dwc_read_page.py
│       │   │   ├── dwc_update_page.py
│       │   │   └── dwc_delete_page.py
│       │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│       │
│       ├── visit_module/                         # DWC Visit Masters CRUD (26 Tests — Himanshu)
│       │   ├── __init__.py
│       │   ├── README.md
│       │   ├── dwc_visit_data.py                 # Reads 'CRUDmaster-dwc-visit'
│       │   ├── pages/
│       │   │   ├── __init__.py
│       │   │   ├── dwc_master_base_page.py       # Decoupled base page for DWC Visit masters
│       │   │   └── dwc_visit_master_page.py
│       │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│       │
│       └── onexam_module/                        # DWC On Examination Masters CRUD (20 Tests — Mrugank)
│           ├── __init__.py
│           ├── README.md
│           ├── dwc_onexam_data.py                # Reads 'CRUDmaster_dwc_on_examination'
│           ├── pages/
│           │   ├── __init__.py
│           │   ├── dwc_onexam_base_page.py
│           │   ├── dwc_onexam_create_page.py
│           │   ├── dwc_onexam_read_page.py
│           │   ├── dwc_onexam_update_page.py
│           │   └── dwc_onexam_delete_page.py
│           └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│
├── Jenkinsfile                                   # Declarative Jenkins CI/CD pipeline (Headless E2E, JUnit & Artifacts)
├── conftest.py                                   # Root pytest config, browser/SSO fixtures, ordering & screenshot hooks
├── pytest.ini                                    # Pytest discovery, pythonpath, addopts, & custom markers
├── pyrightconfig.json                            # Pyright / IDE import path configuration
├── requirements.txt                              # Python package requirements
├── .env.example                                  # Environment variable template (NO live secrets)
├── .gitignore                                    # Ignores .env, .auth/, reports/, screenshots/, __pycache__/
└── README.md                                     # Repository master documentation
```

*(Note: Runtime output folders `.auth/`, `reports/`, and `screenshots/` are generated locally on execution and ignored by Git via `.gitignore`.)*

---

## 📊 Test Inventory & Excel Mapping (345 Tests)

Every test suite maps 1:1 to a dedicated worksheet inside [`test_data/Rasayu_Test_Cases.xlsx`](./test_data/Rasayu_Test_Cases.xlsx) and [`test_data/Rasayu_Test_Data.xlsx`](./test_data/Rasayu_Test_Data.xlsx).

| Domain / Clinic | Module | Excel Sheet Name | Owner | Feature Branch | POS | NEG | Total | Key Functional Scope |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Transaction Management** | **Baseline Visit CRF** | `CRUDtransaction-baseline` | **Himanshu** | `feat/transaction-baseline-crud` | 25 | 10 | **35** | Dynamic active/editable patient selection (skipping deceased/view-only records), Demographics, Allergies, Diagnosis, Comorbidities, Meds/Chemo, Hetu Sevan, Physician Opinion + negative guards. |
| **Transaction Management** | **On Examination** | `CRUDtransaction-OnExam` | **Himanshu** | `feat/transaction-onexam-crud` | 18 | 13 | **31** | 14 clinical sections (General, Vitals, Systemic, Ashtavidha Pariksha), BMI/unit converter modals, photo upload validations, repeater row CRUD, draft/submit flows. |
| **Transaction Management** | **Visit & Intervisit** | `CRUDtransaction-visit` | **Mrugank** | `feat/transaction-visit-crud` | 27 | 15 | **42** | Follow-up Visit & Intervisit clinical forms, `FormExecutor` orchestration, save/update/delete workflows, dependent dropdown & date validation guards. |
| **RAC Clinic Masters** | **Baseline Module** | `CRUDmaster-rac-baseline` | **Himanshu** | `rac/baseline` | 50 | 23 | **73** | Standalone, dependent child, Hetu Sevan, & Physician Opinion masters, pagination, search/sort, history audit modals, clinic isolation, referential integrity checks. |
| **RAC Clinic Masters** | **Visit Module** | `CRUDmaster-rac-visit` | **Himanshu** | `rac/visit` | 16 | 11 | **27** | Follow-up visit clinical masters (Symptom Type, Tolerability, Progression, ADR, Compliance), accordion counts, keyboard shortcuts, RBAC/duplicate checks. |
| **RAC Clinic Masters** | **On Examination Module** | `CRUDmaster_rac_on_examination` | **Mrugank** | `rac/onexam-master-crud` | 14 | 6 | **20** | 22 RAC On-Exam sub-modules (BP Position, Vision Scale, Pulse, Ashtavidha Pariksha, Palpation, Percussion, Photo Site), sorting, clinic isolation, referential checks. |
| **RAC Clinic Masters** | **ICU Module** | `CRUDmaster-icu-rac` | **Himanshu** | `rac/icu-master-crud` | 25 | 16 | **41** | 20 RAC ICU sub-modules (BP Position, PR/RR Range, Ventilator Mode & Group, FiO2, PEEP, RT Feed, GCS, Sedation, Pupillary Reaction), multi-row Ctrl+Enter & Alt+S shortcuts. |
| **DWC Clinic Masters** | **Baseline Module** | `CRUDmaster_dwc_baseline` | **Mrugank** | `dwc/baseline` | 50 | 21 | **71** | DWC Baseline clinical masters (Marital Status, Agni/Koshtha/Prakriti/Vikriti, Comorbidities, Medicine Generic/Brand), parent-child CRUD, status toggles, negative guards. |
| **DWC Clinic Masters** | **Visit Module** | `CRUDmaster-dwc-visit` | **Himanshu** | `dwc/visit` | 16 | 10 | **26** | DWC Visit masters (Vital Signs, Wellness Score, Routine Adherence, Dietary Logs, Session Feedback), decoupled base page, blank/duplicate/cancel validations. |
| **DWC Clinic Masters** | **On Examination Module** | `CRUDmaster_dwc_on_examination` | **Mrugank** | `dwc/onexam-master-crud` | 14 | 6 | **20** | 48 DWC On-Exam sub-modules (Vitals, Ashtavidha Pariksha, Clinical Groupings, Lymph Node/Palpation/Percussion), sorting & clinic isolation. |
| **Total Repository** | **10 Modules** | **10 Sheets** | **Himanshu & Mrugank** | **PRs Merged / Active** | **255** | **131** | **386** | **0 Collection Errors — 100% Dynamic Data-Driven Coverage** |

---

## 🚀 Quick Start & Environment Setup

### 1. Prerequisites
- **Python 3.10+** (verified on Python 3.12 / 3.13)
- **Git** & **GitHub CLI (`gh`)** (optional, for PR management)
- **Chromium** (installed automatically via Playwright)

### 2. Installation
```powershell
# Clone repository
git clone https://github.com/himanshu-prakash-test/rasayu-automation-testing.git
cd rasayu-automation-testing

# Create and activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# (On macOS/Linux: source .venv/bin/activate)

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright Chromium browser
playwright install chromium
```

### 3. Configure `.env`
Copy [`.env.example`](./.env.example) to `.env` (never commit `.env` to Git):
```powershell
cp .env.example .env
```
Populate `.env`:
```ini
BASE_URL=http://54.169.232.62/admin/
MAIN_APP_URL=https://rasayu-stg.corecotechnologies.com/
ADMIN_USERNAME=ADMIN
ADMIN_PASSWORD=your_secure_password_here

DEFAULT_CLINIC=RAC
HEADLESS=true
BROWSER_TIMEOUT=30000
VIEWPORT_WIDTH=1920
VIEWPORT_HEIGHT=1080
AUTO_OPEN_REPORT=false

# Optional dynamic patient overrides (leave blank to auto-detect editable patient)
DEFAULT_PATIENT_ID=
DEFAULT_PATIENT_NAME=
```

---

## 💻 Test Execution Guide (CLI Commands)

### 1. Full Suite & Verification
```powershell
# Verify test discovery across all 386 tests without running browser
pytest --collect-only -q

# Run all 386 tests in headless mode (default; positive suites run before negative suites)
pytest

# Run with visible Chromium browser
pytest --headed

# Bypass cached SSO auth state (forces fresh login per run)
$env:DISABLE_AUTH_CACHE="1"; pytest
```

### 2. Run by Domain or Clinic
```powershell
# All Transaction Management tests (108 tests)
pytest transaction_management/

# All Master Management tests (278 tests)
pytest master_management/

# RAC Clinic Masters (161 tests)
pytest master_management/rac_clinic_masters/

# DWC Clinic Masters (117 tests)
pytest master_management/dwc_clinic_masters/
```

### 3. Run by Individual Module
```powershell
# Transaction Modules
pytest transaction_management/baseline_module/     # 35 tests
pytest transaction_management/onexam_module/       # 31 tests
pytest transaction_management/visit_module/        # 42 tests

# RAC Clinic Master Modules
pytest master_management/rac_clinic_masters/baseline_module/   # 73 tests
pytest master_management/rac_clinic_masters/visit_module/      # 27 tests
pytest master_management/rac_clinic_masters/onexam_module/     # 20 tests
pytest master_management/rac_clinic_masters/icu_module/        # 41 tests

# DWC Clinic Master Modules
pytest master_management/dwc_clinic_masters/baseline_module/   # 71 tests
pytest master_management/dwc_clinic_masters/visit_module/      # 26 tests
pytest master_management/dwc_clinic_masters/onexam_module/     # 20 tests
```

### 4. Filter by Markers, CRUD Operation, Polarity, or Test ID
```powershell
# By pytest marker (-m)
pytest -m "baseline and positive"
pytest -m "onexam and negative"
pytest -m "intervisit"
pytest -m "rac and create"

# By keyword (-k)
pytest -k "create"
pytest -k "read"
pytest -k "upd or update"
pytest -k "del or delete"

# By Test Case ID
pytest -k "TC-POS-ONEXAM-01"
pytest -k "TC-CREATE-POS-ONEXAM-RAC-01"
```

---

## 📈 CI/CD Pipeline, Reports & Evidence

- **GitHub Actions CI (`.github/workflows/clinical_automation_ci.yml`)**:
  - Automatically triggers on `push` / `pull_request` targeting `main`, plus manual `workflow_dispatch` runs selecting target directory, pytest marker, and browser (`chromium`, `firefox`, `webkit`).
  - Installs dependencies and Chromium system libraries (`playwright install --with-deps chromium`), runs headless pytest, and uploads `reports/` & `screenshots/` artifacts for **30 days**.
- **Generated Local Artifacts**:
  - `reports/pytest-report.html` — Self-contained `pytest-html` report.
  - `reports/rasayu_clinical_report_<timestamp>.html` — Branded Coreco HTML dashboard with pass/fail KPIs and failure traces.
  - `reports/junit.xml` — CI-compatible JUnit XML test report.
  - `**/screenshots/<TC-ID>.png` — Isolated per-module screenshots inside each module folder (`<module>/screenshots/`), safe for parallel runs (cleared per active module on run start; 100-file FIFO ceiling).

---

## 🌿 Git Branching & Pull Request Workflow

Direct pushes to `main` are **strictly prohibited**. All updates follow a clean **Feature Branch -> Pull Request -> Conflict-Free Merge** lifecycle:

1. Branch from up-to-date `main`:
   ```powershell
   git checkout main
   git pull origin main
   git checkout -b <type>/<scope-name>
   ```
2. Verify test collection (`pytest --collect-only -q`) and commit to the feature branch.
3. Push branch and raise a Pull Request against `main`:
   ```powershell
   git push -u origin <type>/<scope-name>
   gh pr create --base main --head <type>/<scope-name> --title "..." --body "..."
   ```
4. Merge via PR into `main` cleanly (`gh pr merge`).
