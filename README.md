# Rasayu Clinical Management Portal — Automation Testing Framework

Enterprise-grade, modular end-to-end UI test automation framework built with **Python**, **Playwright**, and **pytest** for the **Rasayu Clinical Management Portal**.

- **Main Clinical Portal (`MAIN_APP_URL`)**: `https://rasayu-stg.corecotechnologies.com/`
- **Admin & SSO Portal (`BASE_URL`)**: `http://54.169.232.62/admin/`
- **Repository**: [himanshu-prakash-test/rasayu-automation-testing](https://github.com/himanshu-prakash-test/rasayu-automation-testing)
- **Collected Clinical Coverage**: **535 Collected End-to-End Tests** across **14 Modules** (**108** Transaction Management + **427** Master Management; `342` Positive + `193` Negative via pytest markers), plus **9** offline framework security unit tests in [`shared_tools/tests/`](./shared_tools/tests/test_framework_security.py). Verify live collection anytime via `pytest --collect-only -q --strict-markers -o addopts=""`.

---

## 📑 Table of Contents

1. [Frameworks, Libraries & Tooling](#-frameworks-libraries--tooling)
2. [Automation Execution Flow & Architecture](#-automation-execution-flow--architecture)
3. [Team Contributions — Branch-Wise Breakdown](#-team-contributions--branch-wise-breakdown)
4. [Detailed Repository Structure](#-detailed-repository-structure)
5. [Test Inventory & Excel Mapping (14 Modules / 535 Collected Tests)](#-test-inventory--excel-mapping-14-modules--535-collected-tests)
6. [Quick Start & Environment Setup](#-quick-start--environment-setup)
7. [Test Execution Guide (CLI Commands)](#-test-execution-guide-cli-commands)
8. [CI/CD Pipeline, Reports & Evidence](#-cicd-pipeline-reports--evidence)
9. [Git Branching & Pull Request Workflow](#-git-branching--pull-request-workflow)

---

## 🛠️ Frameworks, Libraries & Tooling

All dependencies and runner plugins are configured in [`requirements.txt`](./requirements.txt), [`pytest.ini`](./pytest.ini), and [`conftest.py`](./conftest.py).

| Category | Framework / Library | Version / Config | Role in Framework |
| :--- | :--- | :--- | :--- |
| **Browser Engine** | **Playwright** & **`pytest-playwright`** | `playwright>=1.50.0`, `pytest-playwright>=0.5.0` | Drives **Chromium** (primary supported engine; headless by default, `--headed` supported) with strict TLS verification (`IGNORE_HTTPS_ERRORS=false`) and OS sandboxing enabled by default (`CHROMIUM_NO_SANDBOX=false`). |
| **Test Runner** | **pytest** | `pytest>=8.0.0` | Test discovery (`test_*.py`, `Test*`, `test_*` inside `master_management` & `transaction_management`), fixture scoping, custom markers (`positive`, `negative`, `smoke`, `rac`, `dwc`, `baseline`, `visit`, `intervisit`, `onexam`, `icu`, `bio_img`, `proc_cert_diet`, `ayu_cc_ques`, `create`, `read`, `update`, `delete`), and lifecycle hooks. |
| **Retry Mechanism** | **pytest-rerunfailures** | `pytest-rerunfailures>=14.0` | Configured via `addopts` (`--reruns 1 --reruns-delay 2`) in `pytest.ini` to mitigate transient network/UI timing flakiness without masking deterministic bugs. |
| **Data-Driven Engine** | **OpenPyXL** + Python `@dataclass` | `openpyxl>=3.1.2` | Dynamically parses `test_data/Rasayu_Test_Cases.xlsx` & `test_data/Rasayu_Test_Data.xlsx` via `@lru_cache` readers and universal pipe/newline payload tokenizers (`parse_payload`), achieving **100% Zero Hardcoding**. |
| **Configuration & Secrets** | **python-dotenv** + Frozen `@dataclass` | `python-dotenv>=1.0.0` | Loads `.env` credentials, TLS/sandbox opt-ins (`IGNORE_HTTPS_ERRORS`, `CHROMIUM_NO_SANDBOX`), and URL/text secret redaction utilities in `shared_tools/utils/env_config.py`. |
| **HTML & CI Reporting** | **`pytest-html`** + Custom **`PytestReporterPlugin`** + JUnit XML | `pytest-html>=4.0.0` | Produces `reports/pytest-report.html`, JUnit XML (`reports/junit.xml`), and Coreco-branded dashboards (`reports/rasayu_clinical_report_*.html`) with automatic credential/token redaction and screenshots. |
| **API / HTTP Utilities** | **Requests** | `requests>=2.31.0` | Lightweight HTTP client support for helper utilities and environment/API checks. |
| **Desktop Notification** | **Tkinter (Python stdlib)** | `shared_tools/popup/summary_popup.py` | Displays an interactive end-of-run summary dialog locally with a one-click report launcher (automatically bypassed when `CI=true`, `GITHUB_ACTIONS=true`, or headless Linux without `DISPLAY`). |
| **CI/CD Automation** | **Jenkins & GitHub Actions** | `Jenkinsfile` & `.github/workflows/clinical_automation_ci.yml` | GitHub Actions validates syntax, offline unit security checks, dynamic collection counts, and a secret-guarded read-only `-m "smoke and read"` gate on pushes/PRs, plus Chromium manual dispatch; Jenkins mirrors `TARGET_SUITE` (`smoke` supported), `PYTEST_MARKER`, `BROWSER=chromium`, TLS/sandbox flags, JUnit, and artifacts. |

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
5. **SSO Session Pre-Authentication, API Validation & Caching (`session_storage_state` & `authenticated_page`)**:
   - Logs in once per session via [`LoginPage`](./shared_tools/auth/login_page.py): opens Django Grappelli `/admin/`, authenticates (passwords masked via `BasePage.safe_fill`), triggers the `#grp-sso-trigger` SSO token exchange into `MAIN_APP_URL` (`sso_code` scrubbed from logs), and stores `.auth/session_storage_state.json` alongside non-secret fingerprint metadata `.auth/session_meta.json` (2-hour TTL; disabled with `DISABLE_AUTH_CACHE=1`).
   - Subsequent tests hydrate isolated contexts (`ignore_https_errors=config.ignore_https_errors`, default `False`) and validate session authenticity against **both** protected SPA UI elements and **`GET /api/v1/auth/me`** (`HTTP 200` with user payload). Invalid, corrupted, cross-environment, or expired caches are automatically evicted and recovered via fresh SSO login.
6. **Clinic Switching & Dynamic Patient Filtering**:
   - **Master Management**: Each module's `tests/conftest.py` activates the target clinic (`RAC` or `DWC`) on the `/masters` workspace via shared base page helpers before executing master CRUD operations.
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
| **Himanshu Raj Prakash** | `himanshu-prakash-test` / `himanshuprakash-cyber` | Core Framework (`shared_tools/`), CI/CD, Auth Cache & Runner Ordering, Transaction Baseline & OnExam Modules, RAC Baseline/Visit/ICU/Bio-Img/Proc-Cert-Diet/Ayu-CC-Ques Masters, DWC Visit Masters, Repo Hygiene | **20 Merged PRs** (`#1`–`#8`, `#13`–`#19`, `#21`–`#25`) | **339 Collected Tests** + Core Architecture |
| **Mrugank Kapse** | `MrugankKapse-test` | Transaction Visit & Intervisit Module, DWC Baseline & All-Other Remaining Masters, RAC & DWC OnExam Masters, `.env.example` overrides, `CustomLogger` & Core Test Data Standardization | **5 Merged PRs** (`#9`–`#12`, `#20`) + Core Commits | **196 Collected Tests** + Core Refactors |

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
| **`docs/detailed-readme`**, **`fix/ci-workflow-checks`**, **`rac/icu-master-crud`**, **`fix/per-module-screenshots`**, **`fix/per-module-isolation-all-modules`**, **`chore/track-module-screenshots-dirs`**, **`fix/icu-module-failures`** | **Himanshu** | [PR #13](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/13)–[PR #19](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/19) | `0d4611e` | Documented full architecture & branch history (`#13`), fixed PR CI checks (`#14`), delivered **RAC ICU Masters** + `Jenkinsfile` (`#15`), isolated per-module `screenshots/` folders across all modules (`#16`–`#18`), and resolved 13 ICU script issues (`#19`). | **41 Tests** + Infra | ✅ Merged |
| **`dwc/allother_remaining_module`** | **Mrugank** | [PR #20](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/20) | `a995801` | Implemented **DWC All-Other Remaining Masters** CRUD (`dwc_all_master_page.py`, Read/Update/Delete pages, `dwc_all_data.py`) mapped to `CRUDmaster_dwc_all`. | **43 Tests** | ✅ Merged |
| **`rac/bio-img-master-crud`**, **`rac/proc-cert-diet-master-crud`**, **`rac/ayu-cc-ques-master-crud`**, **`chore/remove-redundant-files`** | **Himanshu** | [PR #21](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/21)–[PR #25](https://github.com/himanshu-prakash-test/rasayu-automation-testing/pull/25) | `5664d88` | Added **RAC Biochemical & Imaging** (`#21`, 27 tests), **RAC Procedure, Certificates & Diet** (`#22`/`#23`, 40 tests), **RAC Ayurvedic, Case Closure & Questionnaires** (`#24`, 39 tests), and pruned redundant base/conftest duplicates (`#25`). | **106 Tests** + Cleanup | ✅ Merged |
| **`main`** | **Both** | All (`#1`–`#25`) | `5664d88` | Integrated production baseline with **14 clinical modules** and CI checks (`pytest --collect-only` = **535 tests**). | **535 Collected** | ✅ Active Base |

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
│       ├── env_config.py                         # Frozen EnvironmentConfig, TLS/sandbox flags & secret redaction helpers
│       ├── logger.py                             # CustomLogger (info, debug, warning, error)
│       └── screenshot_manager.py                 # Session screenshot reset, TC-ID naming, & 100-file FIFO retention
│   └── tests/
│       ├── __init__.py
│       └── test_framework_security.py            # Offline unit tests for auth validation, redaction & Chromium defaults
│
├── test_data/                                    # Single Source of Truth Excel Workbooks (Multi-Sheet Clinical Suites)
│   ├── Rasayu_Test_Cases.xlsx                    # Standardized manual test case steps, preconditions & expected results
│   └── Rasayu_Test_Data.xlsx                     # Dynamic test datasets, payloads & validation strings across all modules
│
├── transaction_management/                       # Patient Clinical Transaction Modules (108 Tests)
│   ├── __init__.py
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
├── master_management/                            # Master Data Configuration Modules (427 Collected Tests)
│   ├── __init__.py
│   │
│   ├── rac_clinic_masters/                       # Rasayu Ayurved Clinic (RAC) Masters (267 Collected Tests)
│   │   ├── __init__.py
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
│   │   │   │   └── master_delete_page.py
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
│   │   ├── onexam_module/                        # RAC On Examination Masters CRUD (20 Tests — Mrugank)
│   │   │   ├── __init__.py
│   │   │   ├── README.md
│   │   │   ├── rac_onexam_data.py                # Reads 'CRUDmaster_rac_on_examination'
│   │   │   ├── pages/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── rac_onexam_base_page.py
│   │   │   │   ├── rac_onexam_create_page.py
│   │   │   │   ├── rac_onexam_read_page.py
│   │   │   │   ├── rac_onexam_update_page.py
│   │   │   │   └── rac_onexam_delete_page.py
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   ├── biochemical_and_imaging_module/       # RAC Biochemical & Imaging Masters CRUD (27 Tests — Himanshu)
│   │   │   ├── __init__.py
│   │   │   ├── README.md
│   │   │   ├── rac_bio_img_data.py               # Reads 'CRUDrac_bio_img'
│   │   │   ├── pages/                            # __init__.py, rac_bio_img_{base,create,read,update,delete}_page.py
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   ├── procedure_cert_diet_module/           # RAC Procedure, Certificates & Diet CRUD (40 Tests — Himanshu)
│   │   │   ├── __init__.py
│   │   │   ├── README.md
│   │   │   ├── rac_proc_cert_diet_data.py        # Reads 'CRUDrac_proc_cert_diet'
│   │   │   ├── pages/                            # __init__.py, rac_proc_cert_diet_{base,create,read,update,delete}_page.py
│   │   │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │   │
│   │   └── ayurvedic_case-closure_ques_module/   # RAC Ayurvedic, Case Closure & Questionnaires CRUD (39 Tests — Himanshu)
│   │       ├── __init__.py
│   │       ├── README.md
│   │       ├── rac_ayu_cc_ques_data.py           # Reads 'CRUDrac_ayu_cc_ques'
│   │       ├── pages/                            # __init__.py, rac_ayu_cc_ques_{base,create,read,update,delete}_page.py
│   │       └── tests/                            # acq_fixtures.py, create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│   │
│   └── dwc_clinic_masters/                       # Doctor Wellness Clinic (DWC) Masters (160 Collected Tests)
│       ├── __init__.py
│       ├── README.md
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
│       │   │   └── dwc_visit_master_page.py      # Inherits shared DwcMasterBasePage from baseline_module
│       │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│       │
│       ├── onexam_module/                        # DWC On Examination Masters CRUD (20 Tests — Mrugank)
│       │   ├── __init__.py
│       │   ├── README.md
│       │   ├── dwc_onexam_data.py                # Reads 'CRUDmaster_dwc_on_examination'
│       │   ├── pages/
│       │   │   ├── __init__.py
│       │   │   ├── dwc_onexam_base_page.py
│       │   │   ├── dwc_onexam_create_page.py
│       │   │   ├── dwc_onexam_read_page.py
│       │   │   ├── dwc_onexam_update_page.py
│       │   │   └── dwc_onexam_delete_page.py
│       │   └── tests/                            # create/, read/, update/, delete/ (*_pos.py & *_neg.py)
│       │
│       └── allother_remaining_module/            # DWC All Other Remaining Masters CRUD (43 Tests — Mrugank)
│           ├── __init__.py
│           ├── README.md
│           ├── dwc_all_data.py                   # Reads 'CRUDmaster_dwc_all'
│           ├── pages/                            # __init__.py, dwc_all_{master,read,update,delete}_page.py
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

## 📊 Test Inventory & Excel Mapping (14 Modules / 535 Collected Tests)

Every clinical suite maps 1:1 to a dedicated worksheet inside [`test_data/Rasayu_Test_Cases.xlsx`](./test_data/Rasayu_Test_Cases.xlsx) and [`test_data/Rasayu_Test_Data.xlsx`](./test_data/Rasayu_Test_Data.xlsx).

> **Collected vs. Executed Metrics:** Counts below represent **dynamically collected tests** verified via `pytest --collect-only --strict-markers -o addopts=""` and marker filtering (`-m positive` / `-m negative`), not live test pass/fail execution outcomes.

| Domain / Clinic | Module | Excel Sheet Name | Owner | Feature Branch / PR | POS | NEG | Collected | Key Functional Scope |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Transaction Management** | **Baseline Visit CRF** | `CRUDtransaction-baseline` | **Himanshu** | `feat/transaction-baseline-crud` (PR #2, #3) | 25 | 10 | **35** | Dynamic active/editable patient selection (skipping deceased/view-only records), Demographics, Allergies, Diagnosis, Comorbidities, Meds/Chemo, Hetu Sevan, Physician Opinion + negative guards (`TC-BASE-READ-POS-01` marked `@pytest.mark.smoke`). |
| **Transaction Management** | **On Examination** | `CRUDtransaction-OnExam` | **Himanshu** | `feat/transaction-onexam-crud` (PR #4) | 18 | 13 | **31** | 14 clinical sections (General, Vitals, Systemic, Ashtavidha Pariksha), BMI/unit converter modals, photo upload validations, repeater row CRUD, draft/submit flows. |
| **Transaction Management** | **Visit & Intervisit** | `CRUDtransaction-visit` | **Mrugank** | `feat/transaction-visit-crud` (PR #10) | 27 | 15 | **42** | Follow-up Visit & Intervisit clinical forms, `FormExecutor` orchestration, save/update/delete workflows, dependent dropdown & date validation guards. |
| **RAC Clinic Masters** | **Baseline Module** | `CRUDmaster-rac-baseline` | **Himanshu** | `rac/baseline` (PR #5) | 50 | 23 | **73** | Standalone, dependent child, Hetu Sevan, & Physician Opinion masters, pagination, search/sort, history audit modals, clinic isolation (`TC-RAC-BASE-READ-POS-01` marked `@pytest.mark.smoke`). |
| **RAC Clinic Masters** | **Visit Module** | `CRUDmaster-rac-visit` | **Himanshu** | `rac/visit` (PR #6) | 16 | 11 | **27** | Follow-up visit clinical masters (Symptom Type, Tolerability, Progression, ADR, Compliance), accordion counts, keyboard shortcuts, RBAC/duplicate checks. |
| **RAC Clinic Masters** | **On Examination Module** | `CRUDmaster_rac_on_examination` | **Mrugank** | `rac/onexam-master-crud` (PR #12) | 14 | 6 | **20** | 22 RAC On-Exam sub-modules (BP Position, Vision Scale, Pulse, Ashtavidha Pariksha, Palpation, Percussion, Photo Site), sorting, clinic isolation, referential checks. |
| **RAC Clinic Masters** | **ICU Module** | `CRUDmaster-icu-rac` | **Himanshu** | `rac/icu-master-crud` (PR #15, #19) | 25 | 16 | **41** | 20 RAC ICU sub-modules (BP Position, PR/RR Range, Ventilator Mode & Group, FiO2, PEEP, RT Feed, GCS, Sedation, Pupillary Reaction), multi-row Ctrl+Enter & Alt+S shortcuts. |
| **RAC Clinic Masters** | **Biochemical & Imaging** | `CRUDrac_bio_img` | **Himanshu** | `rac/bio-img-master-crud` (PR #21) | 17 | 10 | **27** | 10 sub-modules across Biochemical Report/Parameters & Imaging Masters, dependent parameter/investigation types & disease diagnostic mappings. |
| **RAC Clinic Masters** | **Procedure, Certificates & Diet** | `CRUDrac_proc_cert_diet` | **Himanshu** | `rac/proc-cert-diet-master-crud` (PR #22, #23) | 22 | 18 | **40** | 12 sub-modules across Procedure (7), Certificates (2), and Diet (3), including downstream deactivation & duplicate checks. |
| **RAC Clinic Masters** | **Ayurvedic, Case Closure & Questionnaires** | `CRUDrac_ayu_cc_ques` | **Himanshu** | `rac/ayu-cc-ques-master-crud` (PR #24) | 21 | 18 | **39** | 10 sub-modules across Ayurvedic (1), Case Closure (6), and Questionnaires (3) including template configuration & code mappings. |
| **DWC Clinic Masters** | **Baseline Module** | `CRUDmaster_dwc_baseline` | **Mrugank** | `dwc/baseline` (PR #9) | 50 | 21 | **71** | DWC Baseline clinical masters (Marital Status, Agni/Koshtha/Prakriti/Vikriti, Comorbidities, Medicine Generic/Brand), parent-child CRUD, status toggles (`TC-READ-POS-MASTER-DWC-01` marked `@pytest.mark.smoke`). |
| **DWC Clinic Masters** | **Visit Module** | `CRUDmaster-dwc-visit` | **Himanshu** | `dwc/visit` (PR #7, #25) | 16 | 10 | **26** | DWC Visit masters (Vital Signs, Wellness Score, Routine Adherence, Dietary Logs, Session Feedback) inheriting shared `DwcMasterBasePage`. |
| **DWC Clinic Masters** | **On Examination Module** | `CRUDmaster_dwc_on_examination` | **Mrugank** | `dwc/onexam-master-crud` (PR #11) | 14 | 6 | **20** | 48 DWC On-Exam sub-modules (Vitals, Ashtavidha Pariksha, Clinical Groupings, Lymph Node/Palpation/Percussion), sorting & clinic isolation. |
| **DWC Clinic Masters** | **All Other Remaining Modules** | `CRUDmaster_dwc_all` | **Mrugank** | `dwc/allother_remaining_module` (PR #20, #25) | 27 | 16 | **43** | Remaining DWC master accordions (Physician Reports, Ayurvedic, Biochemical/Imaging, Certificates/Diet, Case Closure, Questionnaires). |
| **Total Clinical E2E** | **14 Modules** | **14 Sheets** | **Himanshu & Mrugank** | **Merged (`#1`–`#25`)** | **342** | **193** | **535** | **0 Collection Errors — 100% Dynamic Excel-Driven Discovery** |
| **Framework Security Unit** | `shared_tools/tests/` | N/A (Offline) | Framework | `test_framework_security.py` | — | — | **9** | Offline checks (auth cache TTL/corruption/env recovery, `/api/v1/auth/me` mock validation, secret redaction, Chromium/TLS defaults). |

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

# Browser Security Overrides (secure defaults keep TLS verification & Chromium sandbox ON)
IGNORE_HTTPS_ERRORS=false
CHROMIUM_NO_SANDBOX=false
```

---

## 💻 Test Execution Guide (CLI Commands)

### 1. Verification, Security & Non-Destructive Smoke Commands
```powershell
# Compile all Python modules
python -m compileall -q shared_tools master_management transaction_management conftest.py

# Run offline framework security, auth cache & redaction unit tests (9 tests)
python -m pytest shared_tools/tests -v --strict-markers -o addopts=""

# Dynamically verify test discovery across all 14 clinical modules (strict markers)
python -m pytest --collect-only -q --strict-markers -o addopts=""

# Run non-destructive read-only smoke gate across Transaction, RAC, and DWC (3 tests)
python -m pytest -m "smoke and read" --headless --browser chromium

# Run full regression suite in headless Chromium (positive suites run before negative suites)
pytest --headless --browser chromium

# Run with visible Chromium browser
pytest --headed --browser chromium

# Bypass cached SSO auth state (forces fresh login per run)
$env:DISABLE_AUTH_CACHE="1"; pytest
```

### 2. Run by Domain or Clinic
```powershell
# All Transaction Management tests (108 collected tests)
pytest transaction_management/

# All Master Management tests (427 collected tests)
pytest master_management/

# RAC Clinic Masters (267 collected tests)
pytest master_management/rac_clinic_masters/

# DWC Clinic Masters (160 collected tests)
pytest master_management/dwc_clinic_masters/
```

### 3. Run by Individual Module
```powershell
# Transaction Modules (108 Total)
pytest transaction_management/baseline_module/     # 35 collected tests
pytest transaction_management/onexam_module/       # 31 collected tests
pytest transaction_management/visit_module/        # 42 collected tests

# RAC Clinic Master Modules (267 Total)
pytest master_management/rac_clinic_masters/baseline_module/                  # 73 collected tests
pytest master_management/rac_clinic_masters/visit_module/                     # 27 collected tests
pytest master_management/rac_clinic_masters/onexam_module/                    # 20 collected tests
pytest master_management/rac_clinic_masters/icu_module/                       # 41 collected tests
pytest master_management/rac_clinic_masters/biochemical_and_imaging_module/   # 27 collected tests
pytest master_management/rac_clinic_masters/procedure_cert_diet_module/       # 40 collected tests
pytest master_management/rac_clinic_masters/ayurvedic_case-closure_ques_module/ # 39 collected tests

# DWC Clinic Master Modules (160 Total)
pytest master_management/dwc_clinic_masters/baseline_module/                  # 71 collected tests
pytest master_management/dwc_clinic_masters/visit_module/                     # 26 collected tests
pytest master_management/dwc_clinic_masters/onexam_module/                    # 20 collected tests
pytest master_management/dwc_clinic_masters/allother_remaining_module/        # 43 collected tests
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
  - Automatically triggers on `push` / `pull_request` targeting `main` / `master`, running syntax validation (`compileall`), offline framework security unit tests (`shared_tools/tests/`), and dynamic `--strict-markers` pytest collection without running destructive CRUD tests against staging.
  - When real staging credentials are configured via GitHub Secrets (`ADMIN_USERNAME`, `ADMIN_PASSWORD`), automatically executes the non-destructive read-only smoke gate (`-m "smoke and read" --headless --browser chromium`); forks/PRs without staging secrets skip live execution cleanly without false failures.
  - Supports manual `workflow_dispatch` targeting `all`, `smoke`, or individual module paths, optional marker expressions (`-m`), and **Chromium** execution, uploading `reports/` & `**/screenshots/` artifacts for **30 days**. Failures fail the step directly (`continue-on-error` is not used).
- **Jenkins Pipeline (`Jenkinsfile`)**:
  - Mirrors GitHub Actions options cleanly (`TARGET_SUITE` including `smoke`, `PYTEST_MARKER`, `BROWSER=chromium`, `RUN_LIVE_E2E`, `DISABLE_AUTH_CACHE`, `IGNORE_HTTPS_ERRORS=false`, `CHROMIUM_NO_SANDBOX=false`), archives JUnit XML (`reports/junit.xml`) and artifacts (`reports/**, **/screenshots/**`).
- **Browser Security & TLS Defaults**:
  - Chromium runs with strict TLS verification (`IGNORE_HTTPS_ERRORS=false`), OS sandboxing enabled by default (`CHROMIUM_NO_SANDBOX=false`), and without `--disable-web-security`. Exception flags must be explicitly opted into only where an environment requires them.
- **Generated Local Artifacts**:
  - `reports/pytest-report.html` — Self-contained `pytest-html` report.
  - `reports/rasayu_clinical_report_<timestamp>.html` — Branded Coreco HTML dashboard with redacted sensitive parameters/logs.
  - `reports/junit.xml` — CI-compatible JUnit XML test report.
  - `**/screenshots/<TC-ID>.png` — Isolated per-module screenshots inside each module folder (`<module>/screenshots/`), safe for parallel runs (100-file FIFO ceiling).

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
