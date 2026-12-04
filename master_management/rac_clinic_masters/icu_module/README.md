# RAC Clinic Masters — ICU Module

Automated end-to-end CRUD test suite for **RAC Clinic — ICU MASTERS (20)** in `/masters`.

- **Excel Source Sheet**: `CRUDmaster-icu-rac` (`test_data/Rasayu_Test_Cases (5).xlsx` & `test_data/Rasayu_Test_Data (5).xlsx`)
- **Total Tests**: **41 Tests** (`25 Positive` + `16 Negative`)

## Directory Structure

- `rac_icu_data.py`: Zero-hardcoding Excel adapter parsing sub-modules, parent groups, ranges, search strings, and CRUD targets.
- `pages/`:
  - `rac_icu_base_page.py`: Scoped sidebar navigation under `ICU MASTERS (20)`, modal fillers, table search, sorting, pagination, history, and confirmation dialogs.
  - `rac_icu_create_page.py`: Positive & Negative Create workflows across standard, dependent (`Ventilator Mode`), and range (`PR`/`RR`) masters.
  - `rac_icu_read_page.py`: Sidebar/table filtering, column badges, status sorting, pagination, history, collapse/expand, `Ctrl+K` shortcut, and clinic isolation.
  - `rac_icu_update_page.py`: Pre-population, editing parent/range/text/status, keyboard shortcuts, and negative validation/cancel/Esc checks.
  - `rac_icu_delete_page.py`: Safe disposable deletion, active-search delete, confirmation cancel, referential link guard, and Page 2 recovery.
- `tests/`:
  - `create/`: `test_rac_icu_create_pos.py` (7), `test_rac_icu_create_neg.py` (5)
  - `read/`: `test_rac_icu_read_pos.py` (9), `test_rac_icu_read_neg.py` (4)
  - `update/`: `test_rac_icu_upd_pos.py` (6), `test_rac_icu_upd_neg.py` (4)
  - `delete/`: `test_rac_icu_del_pos.py` (3), `test_rac_icu_del_neg.py` (3)

## Execution Commands

```powershell
# Verify collection (41 tests)
pytest master_management/rac_clinic_masters/icu_module --collect-only -q

# Run full RAC ICU module (headless)
pytest -m "rac and icu"

# Run positive / negative suites
pytest -m "icu and positive"
pytest -m "icu and negative"
```
