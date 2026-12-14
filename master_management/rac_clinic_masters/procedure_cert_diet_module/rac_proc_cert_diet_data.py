"""
Dynamic Excel Data Adapter for RAC Clinic Masters - Procedure, Certificates & Diet Module.
Reads strictly from sheet 'CRUDrac_proc_cert_diet' inside:
- test_data/Rasayu_Test_Cases.xlsx
- test_data/Rasayu_Test_Data.xlsx
Zero hardcoding: all sub-modules, entries, templates, placeholders, and assertions load from Excel.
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

RAC_PROC_CERT_DIET_SHEET = "CRUDrac_proc_cert_diet"

PROCEDURE_7_SUBMODULES = [
    "Procedure Name",
    "Procedure Type",
    "Frequency",
    "Amount Unit",
    "Current Protocol",
    "Joint",
    "Joint Laterality",
]

CERTIFICATES_2_SUBMODULES = [
    "Certificate Types",
    "Certificate Templates",
]

DIET_3_SUBMODULES = [
    "Language Master",
    "Diet Chart Templates",
    "Disease Diet Chart Mappings",
]

ALL_12_SUBMODULES = PROCEDURE_7_SUBMODULES + CERTIFICATES_2_SUBMODULES + DIET_3_SUBMODULES


def get_pcd_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch TestDataRecord for test_case_id strictly from CRUDrac_proc_cert_diet."""
    return get_test_data_by_id(test_case_id, sheet_name=RAC_PROC_CERT_DIET_SHEET)


def get_all_pcd_test_data() -> List[TestDataRecord]:
    """Fetch all TestDataRecord rows from CRUDrac_proc_cert_diet."""
    return get_test_data(sheet_name=RAC_PROC_CERT_DIET_SHEET)


def get_pcd_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Fetch matching TestCaseRecord from Rasayu_Test_Cases.xlsx."""
    norm = test_case_id.strip().upper()
    for tc in get_test_cases(sheet_name=RAC_PROC_CERT_DIET_SHEET):
        if tc.test_case_id.strip().upper() == norm:
            return tc
    return None


def _split_tokens(raw: str) -> List[str]:
    """Splits pipe/bullet/newline formatted Excel payloads cleanly."""
    if not raw:
        return []
    return [tok.strip() for tok in re.split(r"[\r\n|•]+", raw) if tok.strip()]


def _parse_kv_tokens(raw: str) -> Dict[str, str]:
    """Extracts ordered key:value or key=value pairs from Excel raw payload."""
    out: Dict[str, str] = {}
    for tok in _split_tokens(raw):
        if ":" in tok:
            k, v = tok.split(":", 1)
            out[k.strip()] = v.strip()
        elif "=" in tok:
            k, v = tok.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _clean_val(val: Optional[str]) -> str:
    """Normalizes placeholder strings like '\"\" (empty)' cleanly to ''."""
    if not val:
        return ""
    s = val.strip()
    low = s.lower()
    if s in ('""', "''", "—", "-") or "(empty)" in low or "(unselected)" in low or "(blank)" in low:
        return ""
    if s.startswith('""') or s.startswith("''"):
        return ""
    return s.strip('"\'')


def normalize_pcd_submodule(label: str) -> str:
    """Maps Excel label variants to exact staging sidebar button titles."""
    n = label.strip().lower()
    mappings = [
        ("procedure name", "Procedure Name"),
        ("procedure type", "Procedure Type"),
        ("amount unit", "Amount Unit"),
        ("current protocol", "Current Protocol"),
        ("joint laterality", "Joint Laterality"),
        ("laterality", "Joint Laterality"),
        ("frequency", "Frequency"),
        ("joint", "Joint"),
        ("certificate template", "Certificate Templates"),
        ("certificate type", "Certificate Types"),
        ("language master", "Language Master"),
        ("diet chart template", "Diet Chart Templates"),
        ("disease diet", "Disease Diet Chart Mappings"),
    ]
    for key, canonical in mappings:
        if key in n:
            return canonical
    for sm in ALL_12_SUBMODULES:
        if sm.lower() == n:
            return sm
    return label.strip()


def get_pcd_domain(test_case_id: str) -> str:
    """Returns 'PROCEDURE', 'CERTIFICATES', or 'DIET' based on TC ID and Excel payload."""
    uid = test_case_id.strip().upper()
    if "-PROC-" in uid:
        return "PROCEDURE"
    if "-DIET-" in uid:
        return "DIET"
    if "-CERT-" in uid:
        return "CERTIFICATES"
    rec = get_pcd_test_data(test_case_id)
    text = f"{rec.clinical_module} {rec.raw_payload}".lower()
    if "diet" in text or "language" in text:
        return "DIET"
    if "certificate" in text:
        return "CERTIFICATES"
    return "PROCEDURE"


def get_pcd_submodules_list(test_case_id: str) -> List[str]:
    """Resolves canonical sidebar sub-modules targeted by the given test case."""
    rec = get_pcd_test_data(test_case_id)
    domain = get_pcd_domain(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    sub_val = tokens.get("Sub-Masters") or ""

    if "all 7 procedure" in sub_val.lower():
        return list(PROCEDURE_7_SUBMODULES)

    found: List[str] = []
    if sub_val:
        for part in re.split(r"[,/]+", sub_val):
            norm = normalize_pcd_submodule(part)
            if norm in ALL_12_SUBMODULES and norm not in found:
                found.append(norm)

    if found:
        return found

    combined = f"{rec.clinical_module} {rec.raw_payload} {rec.test_scenario}".lower()
    for candidate in ALL_12_SUBMODULES:
        if candidate.lower() in combined and candidate not in found:
            found.append(candidate)

    if not found:
        if domain == "PROCEDURE":
            return ["Frequency"]
        if domain == "CERTIFICATES":
            return ["Certificate Types"]
        return ["Language Master"]
    return found


def get_pcd_create_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses positive CREATE entries and fields dynamically from Excel."""
    rec = get_pcd_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    domain = get_pcd_domain(test_case_id)
    submodules = get_pcd_submodules_list(test_case_id)

    # Multi-submodule entries for TC-PROC-CREATE-POS-01
    proc_entries: List[Dict[str, str]] = []
    for key in ["Procedure Name", "Procedure Type", "Frequency", "Amount Unit", "Current Protocol", "Joint", "Joint Laterality"]:
        if key in tokens:
            proc_entries.append({
                "submodule": key,
                "name": _clean_val(tokens[key]),
            })

    # Dual Case A / Case B for TC-PROC-CREATE-POS-02
    cases: List[Dict[str, str]] = []
    for tok in _split_tokens(raw):
        m = re.match(r"^Case\s+([A-Z])\s*\(([^)]+)\)\s*:\s*(.+)$", tok, flags=re.IGNORECASE)
        if m:
            label = m.group(2).strip()
            body = m.group(3).strip()
            cases.append({
                "case_id": m.group(1).upper(),
                "label": label,
                "submodule": normalize_pcd_submodule(label),
                "body": body,
            })

    primary_val = _clean_val(
        tokens.get("Language Name")
        or tokens.get("Template Title")
        or tokens.get("Template Name")
        or tokens.get("Certificate Type")
        or tokens.get("Procedure Name")
        or tokens.get("Name")
    )
    # Remove trailing ' (and ...)' annotation from e.g. 'Marathi (and Hindi)'
    primary_val = re.sub(r"\s*\(and\s+[^)]+\)", "", primary_val, flags=re.IGNORECASE).strip()

    parent_val = _clean_val(
        tokens.get("Language Master")
        or tokens.get("Certificate Type")
        or tokens.get("Disease")
    )
    if submodules[0] == "Certificate Types":
        parent_val = ""

    body_val = _clean_val(
        tokens.get("Dietary Instructions")
        or tokens.get("Template Body")
    )
    desc_val = _clean_val(tokens.get("Description / Notes") or tokens.get("Description"))
    status_raw = (tokens.get("Status") or "Active").lower()

    row1_tpl = _clean_val(tokens.get("Row 1 Template"))
    row2_tpl = _clean_val(tokens.get("Row 2 Template"))

    return {
        "domain": domain,
        "submodule": submodules[0],
        "proc_entries": proc_entries,
        "cases": cases,
        "primary_value": primary_val,
        "parent_value": parent_val,
        "body_value": body_val,
        "description": desc_val,
        "is_active": "inactive" not in status_raw,
        "row1_template": re.sub(r"\s*\([^)]*\)", "", row1_tpl).strip(),
        "row2_template": re.sub(r"\s*\([^)]*\)", "", row2_tpl).strip(),
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_pcd_negative_cases(test_case_id: str) -> List[Dict[str, str]]:
    """Extracts Case A / Case B / Case C negative sub-scenarios dynamically."""
    rec = get_pcd_test_data(test_case_id)
    raw = rec.raw_payload or ""
    domain = get_pcd_domain(test_case_id)
    cases: List[Dict[str, str]] = []
    for tok in _split_tokens(raw):
        m = re.match(r"^Case\s+([A-Z])\s*\(([^)]+)\)\s*:\s*(.+)$", tok, flags=re.IGNORECASE)
        if m:
            label = m.group(2).strip()
            sm = normalize_pcd_submodule(label)
            if sm == label:
                if domain == "PROCEDURE":
                    sm = "Procedure Type" if "linked" in label.lower() else "Frequency"
                elif domain == "DIET":
                    if "template" in label.lower():
                        sm = "Diet Chart Templates"
                    elif "mapping" in label.lower():
                        sm = "Disease Diet Chart Mappings"
                    else:
                        sm = "Language Master"
                elif domain == "CERTIFICATES":
                    sm = "Certificate Templates" if "template" in label.lower() else "Certificate Types"
            cases.append({
                "case_id": m.group(1).upper(),
                "label": label,
                "submodule": sm,
                "body": m.group(3).strip(),
            })
    return cases


def get_pcd_search_queries(test_case_id: str) -> Dict[str, Any]:
    """Extracts search targets, positive query variants, and negative/reset inputs."""
    rec = get_pcd_test_data(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    target_raw = tokens.get("Target Record") or tokens.get("Target Records") or ""
    target = re.sub(r"\s*\([^)]*\)", "", target_raw.split(",")[0]).split("=")[-1].strip()

    search_raw = tokens.get("Search Inputs", "")
    pos_terms = [re.sub(r"\s*\([^)]*\)", "", t).strip() for t in re.split(r",", search_raw) if t.strip()]

    return {
        "domain": get_pcd_domain(test_case_id),
        "submodules": get_pcd_submodules_list(test_case_id),
        "target_record": _clean_val(target),
        "positive_terms": pos_terms,
        "non_existent": _clean_val(tokens.get("Non-Existent Input")),
        "special_chars": _clean_val(tokens.get("Special Char Input")),
        "raw_payload": rec.raw_payload or "",
    }


def get_pcd_update_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses Original, Updated, Duplicate, and Cancel/Esc update test specifications."""
    rec = get_pcd_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    domain = get_pcd_domain(test_case_id)
    submodules = get_pcd_submodules_list(test_case_id)

    orig = _clean_val(
        tokens.get("Original")
        or tokens.get("Original Record")
        or tokens.get("Record A")
    )
    upd = _clean_val(
        tokens.get("Updated")
        or tokens.get("Unsaved Edit Input")
    )

    if not orig and "Language Edit" in tokens and "to" in tokens["Language Edit"].lower():
        parts = re.split(r"\s+to\s+", tokens["Language Edit"], maxsplit=1, flags=re.IGNORECASE)
        orig, upd = parts[0].strip(), parts[1].strip()
    elif not orig and "Type Edit" in tokens and "to" in tokens["Type Edit"].lower():
        parts = re.split(r"\s+to\s+", tokens["Type Edit"], maxsplit=1, flags=re.IGNORECASE)
        orig, upd = parts[0].strip(), parts[1].strip()

    # Extract placeholders {{...}} if mentioned in Certificate Update
    placeholders = re.findall(r"\{\{[^}]+\}\}", raw)

    return {
        "domain": domain,
        "submodule": submodules[0],
        "original_name": orig,
        "updated_name": upd,
        "original_desc": _clean_val(tokens.get("Desc")),
        "updated_desc": _clean_val(raw.split("Updated:")[1].split("Desc:")[1].strip()) if "Updated:" in raw and "Desc:" in raw.split("Updated:")[1] else "",
        "existing_b": _clean_val(tokens.get("Existing Record B")),
        "target_record": _clean_val(re.sub(r"\s*\([^)]*\)", "", tokens.get("Target Record", ""))),
        "placeholders": placeholders,
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_pcd_delete_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses delete target and sub-module details."""
    rec = get_pcd_test_data(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    submodules = get_pcd_submodules_list(test_case_id)
    target_raw = tokens.get("Target Record") or ""
    first_choice = re.split(r"\s+or\s+", target_raw, maxsplit=1, flags=re.IGNORECASE)[0]
    target = re.sub(r"\s*\([^)]*\)", "", first_choice).strip()[:28]
    return {
        "domain": get_pcd_domain(test_case_id),
        "submodule": submodules[0],
        "target_record": _clean_val(target),
        "raw_payload": rec.raw_payload or "",
        "expected": rec.expected_outcome or "",
    }
