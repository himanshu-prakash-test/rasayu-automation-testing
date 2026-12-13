"""
Dynamic Excel Data Adapter for RAC Clinic Masters - Biochemical & Imaging Module.
Reads strictly from sheet 'CRUDrac_bio_img' inside:
- test_data/Rasayu_Test_Cases.xlsx
- test_data/Rasayu_Test_Data.xlsx
Zero hardcoding: all sub-modules, records, queries, duplicate variants, and assertions come from Excel.
"""
import re
from typing import Any, Dict, List, Optional

try:
    from shared_tools.data_loader.excel_reader import (
        get_test_data,
        get_test_data_by_id,
        get_test_cases,
    )
    from shared_tools.data_loader.data_models import TestDataRecord, TestCaseRecord
except ImportError:
    from test_data.excel_reader import (
        get_test_data,
        get_test_data_by_id,
        get_test_cases,
    )
    from test_data.data_models import TestDataRecord, TestCaseRecord

RAC_BIO_IMG_SHEET = "CRUDrac_bio_img"

BIO_IMG_10_SUBMODULES = [
    "Biochemical Report",
    "Biochemical Report Parameter",
    "Imaging Modality",
    "Imaging Investigation Type",
    "Imaging Investigation Subtype",
    "Imaging Anatomy",
    "Imaging Laterality",
    "Imaging Abnormality",
    "Imaging Abnormality Location",
    "Disease Diagnostic Tests Mapping",
]

CODE_ENABLED_SUBMODULES = {
    "Biochemical Report Parameter",
    "Imaging Modality",
    "Imaging Anatomy",
    "Imaging Laterality",
}


def get_bio_img_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch TestDataRecord for test_case_id strictly from CRUDrac_bio_img."""
    return get_test_data_by_id(test_case_id, sheet_name=RAC_BIO_IMG_SHEET)


def get_all_bio_img_test_data() -> List[TestDataRecord]:
    """Fetch all TestDataRecord entries from CRUDrac_bio_img."""
    return get_test_data(sheet_name=RAC_BIO_IMG_SHEET)


def get_bio_img_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Fetch matching TestCaseRecord from Rasayu_Test_Cases.xlsx (CRUDrac_bio_img)."""
    norm = test_case_id.strip().upper()
    for tc in get_test_cases(sheet_name=RAC_BIO_IMG_SHEET):
        if tc.test_case_id.strip().upper() == norm:
            return tc
    return None


def _split_tokens(raw_payload: str) -> List[str]:
    """Splits raw Excel payload across newlines, bullets, and pipe delimiters."""
    if not raw_payload:
        return []
    return [tok.strip() for tok in re.split(r"[\r\n•|]+", raw_payload) if tok.strip()]


def _parse_kv_tokens(raw_payload: str) -> Dict[str, str]:
    """Parses Key: Value or Key = Value tokens while preserving first-seen primary ordering."""
    parsed: Dict[str, str] = {}
    for tok in _split_tokens(raw_payload):
        if ":" in tok:
            k, v = tok.split(":", 1)
            parsed[k.strip()] = v.strip()
        elif "=" in tok:
            k, v = tok.split("=", 1)
            parsed[k.strip()] = v.strip()
    return parsed


def _clean_placeholder(val: Optional[str]) -> str:
    """Normalizes Excel blank markers such as '\"\" (empty)' or '—' into empty string."""
    if not val:
        return ""
    s = val.strip()
    lower = s.lower()
    if s in ('""', "''", "—", "-") or "(empty)" in lower or "(blank)" in lower or "(unselected)" in lower:
        return ""
    if s.startswith('""') or s.startswith("''"):
        return ""
    return s.strip('"\'')


def normalize_bio_img_submodule(name: str) -> str:
    """Maps partial Excel sub-master labels to canonical sidebar titles."""
    n = name.strip().lower()
    alias_map = [
        ("biochemical report parameter", "Biochemical Report Parameter"),
        ("biochemical report", "Biochemical Report"),
        ("investigation subtype", "Imaging Investigation Subtype"),
        ("imaging investigation subtype", "Imaging Investigation Subtype"),
        ("investigation type", "Imaging Investigation Type"),
        ("imaging investigation type", "Imaging Investigation Type"),
        ("imaging modality", "Imaging Modality"),
        ("modality", "Imaging Modality"),
        ("abnormality location", "Imaging Abnormality Location"),
        ("location", "Imaging Abnormality Location"),
        ("imaging abnormality", "Imaging Abnormality"),
        ("abnormality", "Imaging Abnormality"),
        ("imaging anatomy", "Imaging Anatomy"),
        ("anatomy", "Imaging Anatomy"),
        ("imaging laterality", "Imaging Laterality"),
        ("laterality", "Imaging Laterality"),
        ("disease diagnostic", "Disease Diagnostic Tests Mapping"),
    ]
    for key, canonical in alias_map:
        if key in n:
            return canonical
    for sm in BIO_IMG_10_SUBMODULES:
        if sm.lower() == n:
            return sm
    return name.strip()


def get_bio_img_submodules_list(test_case_id: str) -> List[str]:
    """
    Extracts list of target sub-modules referenced in Sub-Masters / Clinical Module / Scenario.
    Returns canonical sidebar sub-module names cleanly without duplicates.
    """
    rec = get_bio_img_test_data(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    sub_line = tokens.get("Sub-Masters") or tokens.get("Sub-Master") or ""

    found: List[str] = []
    if sub_line:
        for part in re.split(r"[,/]+", sub_line):
            norm = normalize_bio_img_submodule(part)
            if norm in BIO_IMG_10_SUBMODULES and norm not in found:
                found.append(norm)

    if not found:
        combined = f"{rec.clinical_module} {rec.raw_payload} {rec.test_scenario}".lower()
        for key, canonical in [
            ("biochemical report parameter", "Biochemical Report Parameter"),
            ("biochemical report", "Biochemical Report"),
            ("investigation subtype", "Imaging Investigation Subtype"),
            ("investigation type", "Imaging Investigation Type"),
            ("disease diagnostic", "Disease Diagnostic Tests Mapping"),
            ("abnormality location", "Imaging Abnormality Location"),
            ("imaging abnormality", "Imaging Abnormality"),
            ("laterality", "Imaging Laterality"),
            ("anatomy", "Imaging Anatomy"),
            ("modality", "Imaging Modality"),
            ("pet-ct", "Imaging Modality"),
            ("imaging masters", "Imaging Modality"),
        ]:
            if key in combined and canonical not in found:
                found.append(canonical)

    return found or ["Biochemical Report"]


def get_bio_img_submodule(test_case_id: str) -> str:
    """Returns primary canonical sub-module for test_case_id."""
    return get_bio_img_submodules_list(test_case_id)[0]


def get_bio_img_create_fields(test_case_id: str) -> Dict[str, Any]:
    """
    Parses Create payload fields dynamically from CRUDrac_bio_img:
    supports standalone reports/imaging, code+name modals, parent dropdowns, and disease mappings.
    """
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    sm = get_bio_img_submodule(test_case_id)

    entries: List[Dict[str, str]] = []
    standalone_keys = ["Modality", "Anatomy", "Laterality", "Abnormality", "Abnormality Location"]
    if all(k in tokens for k in ["Modality", "Anatomy", "Laterality"]):
        for key in standalone_keys:
            if key in tokens:
                entries.append({
                    "submodule": normalize_bio_img_submodule(key),
                    "name": _clean_placeholder(tokens[key]),
                    "code": "",
                })

    parent_val = _clean_placeholder(
        tokens.get("Parent Biochemical Report")
        or tokens.get("Parent Modality")
        or tokens.get("Parent Report")
        or tokens.get("Investigation Type")
        or tokens.get("Modality")
        or tokens.get("Disease")
    )
    # Multi-level subtype puts Investigation Type ahead of Modality as direct modal parent
    if sm == "Imaging Investigation Subtype":
        parent_val = _clean_placeholder(tokens.get("Investigation Type") or tokens.get("Modality"))

    primary_val = _clean_placeholder(
        tokens.get("Parameter Name")
        or tokens.get("Investigation Subtype")
        or tokens.get("Investigation Type")
        or tokens.get("Report Name")
        or tokens.get("Name")
    )

    desc_val = _clean_placeholder(tokens.get("Description"))
    status_raw = (tokens.get("Status") or "Active").lower()
    is_active = "inactive" not in status_raw

    return {
        "submodule": sm,
        "entries": entries,
        "primary_value": primary_val,
        "parent_value": parent_val,
        "bio_mapping": _clean_placeholder(tokens.get("Row 1 (Biochemical)") or tokens.get("Test")),
        "img_mapping": _clean_placeholder(tokens.get("Row 2 (Imaging)")),
        "description": desc_val,
        "is_active": is_active,
        "code": _clean_placeholder(tokens.get("Code")),
        "unit": _clean_placeholder(tokens.get("Unit")) or "g/dL",
        "frequency": _clean_placeholder(tokens.get("Frequency")) or "30",
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_bio_img_negative_cases(test_case_id: str) -> List[Dict[str, str]]:
    """
    Parses multi-case lines like 'Case A (Report): ...' / 'Case B (Parameter): ...'
    from negative validation payloads in CRUDrac_bio_img.
    """
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    cases: List[Dict[str, str]] = []
    for line in raw.splitlines():
        line_s = line.strip()
        m = re.match(r"^Case\s+([A-Z])\s*\(([^)]+)\)\s*:\s*(.+)$", line_s, flags=re.IGNORECASE)
        if m:
            label = m.group(2).strip()
            body = m.group(3).strip()
            sm = normalize_bio_img_submodule(label)
            if "biochemical" in rec.test_scenario.lower() or "report" in label.lower():
                if "parameter" in label.lower():
                    sm = "Biochemical Report Parameter"
                else:
                    sm = "Biochemical Report"
            cases.append({
                "case_id": m.group(1).upper(),
                "label": label,
                "submodule": sm,
                "body": body,
            })
    return cases


def get_bio_img_duplicate_inputs(test_case_id: str) -> Dict[str, Any]:
    """Parses duplicate validation inputs (exact, case-insensitive, whitespace-padded)."""
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)

    existing_raw = (
        tokens.get("Existing Record")
        or tokens.get("Existing Records")
        or tokens.get("Existing Pair")
        or ""
    )
    inputs_raw = tokens.get("Inputs Tested") or tokens.get("Duplicate Input") or ""
    variants = [v.strip().strip('"\'') if not v.strip().startswith('"') else v.strip()[1:-1] for v in re.split(r",", inputs_raw) if v.strip()]

    return {
        "submodule": get_bio_img_submodule(test_case_id),
        "existing_raw": existing_raw,
        "variants": variants,
        "disease": _clean_placeholder(existing_raw.split("+")[0].split("=")[-1]) if "+" in existing_raw else "",
        "mapped_test": _clean_placeholder(existing_raw.split("+")[1].split("=")[-1]) if "+" in existing_raw else "",
        "raw_payload": raw,
    }


def get_bio_img_search_queries(test_case_id: str) -> Dict[str, Any]:
    """Parses exact, partial, mixed-case, nonexistent, and special-char search inputs."""
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)

    target = tokens.get("Target Record", "").split("(")[0].strip()
    search_raw = tokens.get("Search Inputs", "")
    # Extract terms cleanly ignoring parenthetical annotations
    terms = [re.sub(r"\s*\([^)]*\)", "", p).strip() for p in re.split(r",", search_raw) if p.strip()]

    return {
        "submodule": get_bio_img_submodule(test_case_id),
        "target_record": target,
        "positive_terms": terms,
        "non_existent": _clean_placeholder(tokens.get("Non-Existent Input")),
        "special_chars": _clean_placeholder(tokens.get("Special Char Input")),
        "raw_payload": raw,
    }


def get_bio_img_read_controls(test_case_id: str) -> Dict[str, Any]:
    """Parses pagination sizes, sorting, and clinic isolation details from Read scenarios."""
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    page_sizes = re.findall(r"(\d+)\s*/\s*Page", raw, flags=re.IGNORECASE)
    return {
        "submodule": get_bio_img_submodule(test_case_id),
        "submodules": get_bio_img_submodules_list(test_case_id),
        "page_sizes": page_sizes or ["15", "20", "50"],
        "rac_record": _clean_placeholder(tokens.get("RAC Test Record")),
        "dwc_record": _clean_placeholder(tokens.get("DWC Test Record")),
        "raw_payload": raw,
    }


def get_bio_img_update_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses Original, Updated, Duplicate, Cancel/Esc inputs for Update suites."""
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    sm = get_bio_img_submodule(test_case_id)

    # Extract Desc fields cleanly from multi-pipe lines
    orig_desc = ""
    upd_desc = ""
    for line in raw.splitlines():
        if line.strip().lower().startswith("original:"):
            m_d = re.search(r"Desc:\s*([^|\n]+)", line, flags=re.IGNORECASE)
            if m_d:
                orig_desc = m_d.group(1).strip()
        elif line.strip().lower().startswith("updated:"):
            m_d = re.search(r"Desc:\s*([^|\n]+)", line, flags=re.IGNORECASE)
            if m_d:
                upd_desc = m_d.group(1).strip()

    orig_name = re.sub(r"\s*\|.*", "", tokens.get("Original", tokens.get("Original Record", tokens.get("Record A", "")))).strip()
    orig_name = re.sub(r"^Subtype\s*=\s*", "", orig_name, flags=re.IGNORECASE)
    orig_name = re.sub(r"\s*\([^)]*\)", "", orig_name).strip()

    upd_name = re.sub(r"\s*\|.*", "", tokens.get("Updated", "")).strip()
    upd_name = re.sub(r"^Subtype\s*=\s*", "", upd_name, flags=re.IGNORECASE)
    upd_name = re.sub(r"\s*\([^)]*\)", "", upd_name).strip()

    return {
        "submodule": sm,
        "original_name": _clean_placeholder(orig_name),
        "original_desc": _clean_placeholder(orig_desc),
        "updated_name": _clean_placeholder(upd_name) or _clean_placeholder(tokens.get("Unsaved Edit Input")),
        "updated_desc": _clean_placeholder(upd_desc),
        "existing_b": _clean_placeholder(tokens.get("Existing Record B")),
        "target_record": _clean_placeholder(tokens.get("Target Record", "").split("(")[0].strip()),
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_bio_img_delete_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses delete targets for unlinked, mapping, and cancel-delete scenarios."""
    rec = get_bio_img_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    sm = get_bio_img_submodule(test_case_id)

    target_raw = tokens.get("Target Record") or tokens.get("Target Mapping") or ""
    target_clean = re.sub(r"\s*\([^)]*\)", "", target_raw).strip()

    return {
        "submodule": sm,
        "target_record": _clean_placeholder(target_clean),
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }
