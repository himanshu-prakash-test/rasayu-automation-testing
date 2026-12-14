# Doctor Wellness Clinic (DWC) Masters Module

Automated CRUD test suites and page objects for **Doctor Wellness Clinic (DWC)** Master Management on the Rasayu Clinical Portal.

## Architecture & Submodules
- **`baseline_module/`**: Covers Disease at Baseline Master CRUD operations (`CRUDmaster_dwc_baseline` — 71 collected tests).
- **`visit_module/`**: Covers Visit Masters CRUD operations (`CRUDmaster-dwc-visit` — 26 collected tests).
- **`onexam_module/`**: Covers DWC On Examination Masters CRUD operations (`CRUDmaster_dwc_on_examination` — 20 collected tests).
- **`allother_remaining_module/`**: Covers all remaining DWC master accordions (`CRUDmaster_dwc_all` — 43 collected tests).

## Running Tests
Run all DWC master tests:
```bash
pytest master_management/dwc_clinic_masters --headless
```

Run only DWC Create tests:
```bash
pytest -m "dwc and create" --headless
```

Run only DWC Visit tests:
```bash
pytest -m "dwc and visit" --headless
```
