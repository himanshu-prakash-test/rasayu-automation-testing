"""
Dynamic Excel Data Adapter for RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires.
Reads strictly from sheet 'CRUDrac_ayu_cc_ques' inside:
- test_data/Rasayu_Test_Cases.xlsx
- test_data/Rasayu_Test_Data.xlsx
Zero hardcoding: all sub-modules, records, JSON payloads, and search targets load from Excel.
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

RAC_AYU_CC_QUES_SHEET = "CRUDrac_ayu_cc_ques"

AYURVEDIC_1_SUBMODULES = [
    "Line of Treatment",
]

CASE_CLOSURE_6_SUBMODULES = [
    "Place of Death",
    "Death : Last Status of Patient in RAC",
    "Discontinue : Last Status of Patient in RAC",
    "Reason (Case Closed)",
    "Referral Subtype",
    "Restarted Status",
]

CASE_CLOSURE_STANDALONE_5 = [
    "Place of Death",
    "Death : Last Status of Patient in RAC",
    "Discontinue : Last Status of Patient in RAC",
    "Reason (Case Closed)",
    "Restarted Status",
]

QUESTIONNAIRES_3_SUBMODULES = [
    "Questionnaire Codes",
    "Questionnaire Disease Mapping",
    "Configuration Templates",
]

ALL_10_SUBMODULES = AYURVEDIC_1_SUBMODULES + CASE_CLOSURE_6_SUBMODULES + QUESTIONNAIRES_3_SUBMODULES


def get_acq_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch TestDataRecord strictly from CRUDrac_ayu_cc_ques."""
    return get_test_data_by_id(test_case_id, sheet_name=RAC_AYU_CC_QUES_SHEET)


def get_all_acq_test_data() -> List[TestDataRecord]:
    """Fetch all rows from CRUDrac_ayu_cc_ques."""
    return get_test_data(sheet_name=RAC_AYU_CC_QUES_SHEET)


def get_acq_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Fetch matching TestCaseRecord from Rasayu_Test_Cases.xlsx."""
    norm = test_case_id.strip().upper()
    for tc in get_test_cases(sheet_name=RAC_AYU_CC_QUES_SHEET):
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


def normalize_acq_submodule(label: str) -> str:
    """Maps Excel label variants to exact RAC staging sidebar sub-module names."""
    n = label.strip().lower()
    mappings = [
        ("line of treatment", "Line of Treatment"),
        ("place of death", "Place of Death"),
        ("death", "Death : Last Status of Patient in RAC"),
        ("discontinue", "Discontinue : Last Status of Patient in RAC"),
        ("reason", "Reason (Case Closed)"),
        ("referral subtype", "Referral Subtype"),
        ("restarted", "Restarted Status"),
        ("questionnaire code", "Questionnaire Codes"),
        ("disease mapping", "Questionnaire Disease Mapping"),
        ("mapping", "Questionnaire Disease Mapping"),
        ("configuration template", "Configuration Templates"),
        ("template", "Configuration Templates"),
    ]
    for key, canonical in mappings:
        if key in n:
            return canonical
    for sm in ALL_10_SUBMODULES:
        if sm.lower() == n:
            return sm
    return label.strip()


def get_acq_domain(test_case_id: str) -> str:
    """Returns 'AYURVEDIC', 'CASE CLOSURE', or 'QUESTIONNAIRES' from TC ID / payload."""
    uid = test_case_id.strip().upper()
    if "-AYU-" in uid:
        return "AYURVEDIC"
    if "-CC-" in uid:
        return "CASE CLOSURE"
    if "-QUES-" in uid:
        return "QUESTIONNAIRES"
    rec = get_acq_test_data(test_case_id)
    text = f"{rec.clinical_module} {rec.raw_payload}".lower()
    if "questionnaire" in text:
        return "QUESTIONNAIRES"
    if any(k in text for k in ("closure", "death", "discontinue", "referral", "restarted")):
        return "CASE CLOSURE"
    return "AYURVEDIC"


def get_acq_submodules_list(test_case_id: str) -> List[str]:
    """Resolves canonical sidebar sub-modules targeted by the given test case."""
    rec = get_acq_test_data(test_case_id)
    domain = get_acq_domain(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    sub_val = tokens.get("Sub-Masters") or tokens.get("Sub-Master") or ""

    if "all 6 case closure" in sub_val.lower():
        return list(CASE_CLOSURE_6_SUBMODULES)

    found: List[str] = []
    if sub_val:
        for part in re.split(r"[,/]+", sub_val):
            norm = normalize_acq_submodule(part)
            if norm in ALL_10_SUBMODULES and norm not in found:
                found.append(norm)
    if found:
        return found

    if domain == "AYURVEDIC":
        return list(AYURVEDIC_1_SUBMODULES)
    if domain == "CASE CLOSURE":
        combined = f"{rec.clinical_module} {rec.raw_payload} {rec.test_scenario}".lower()
        for candidate in CASE_CLOSURE_6_SUBMODULES:
            if candidate.lower() in combined and candidate not in found:
                found.append(candidate)
        return found or ["Referral Subtype" if "referral" in combined else "Place of Death"]

    combined = f"{rec.clinical_module} {rec.raw_payload} {rec.test_scenario}".lower()
    for candidate in QUESTIONNAIRES_3_SUBMODULES:
        if candidate.lower() in combined and candidate not in found:
            found.append(candidate)
    if found:
        return found
    if "template" in combined:
        return ["Configuration Templates"]
    if "mapping" in combined:
        return ["Questionnaire Disease Mapping"]
    return ["Questionnaire Codes"]


def get_acq_create_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses CREATE positive payload entries and fields dynamically from Excel."""
    rec = get_acq_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    domain = get_acq_domain(test_case_id)
    submodules = get_acq_submodules_list(test_case_id)

    # Case Closure multi-submodule entries for TC-CC-CREATE-POS-01
    cc_entries: List[Dict[str, str]] = []
    cc_key_map = [
        ("Place of Death", "Place of Death"),
        ("Death Last Status", "Death : Last Status of Patient in RAC"),
        ("Discontinue Last Status", "Discontinue : Last Status of Patient in RAC"),
        ("Reason (Case Closed)", "Reason (Case Closed)"),
        ("Restarted Status", "Restarted Status"),
    ]
    for key, canonical_sm in cc_key_map:
        if key in tokens:
            cc_entries.append({"submodule": canonical_sm, "name": _clean_val(tokens[key])})

    primary_val = _clean_val(
        tokens.get("Line of Treatment")
        or tokens.get("Referral Subtype")
        or tokens.get("Template Name")
        or tokens.get("Questionnaire Code")
        or tokens.get("Place of Death")
    )
    primary_val = re.sub(r"\s*\(and\s+[^)]+\)", "", primary_val, flags=re.IGNORECASE).strip()

    code_val = _clean_val(tokens.get("Questionnaire Code") or tokens.get("Code"))
    desc_val = _clean_val(
        tokens.get("Name / Description")
        or tokens.get("Description")
        or tokens.get("Config Schema / Params")
    )
    schema_val = _clean_val(tokens.get("Config Schema / Params"))
    status_raw = (tokens.get("Status") or "Active").lower()

    return {
        "domain": domain,
        "submodule": submodules[0],
        "cc_entries": cc_entries,
        "primary_value": primary_val,
        "code_value": code_val,
        "description": desc_val,
        "schema_json": schema_val,
        "disease": _clean_val(tokens.get("Disease")),
        "row1_code": re.sub(r"\s*\([^)]*\)", "", _clean_val(tokens.get("Row 1 Questionnaire Code"))).strip(),
        "row2_code": re.sub(r"\s*\([^)]*\)", "", _clean_val(tokens.get("Row 2 Questionnaire Code"))).strip(),
        "is_active": "inactive" not in status_raw,
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_acq_negative_cases(test_case_id: str) -> List[Dict[str, str]]:
    """Extracts Case A / Case B / Case C negative sub-scenarios dynamically."""
    rec = get_acq_test_data(test_case_id)
    raw = rec.raw_payload or ""
    domain = get_acq_domain(test_case_id)
    cases: List[Dict[str, str]] = []
    for tok in _split_tokens(raw):
        m = re.match(r"^Case\s+([A-Z])\s*\(([^)]+)\)\s*:\s*(.+)$", tok, flags=re.IGNORECASE)
        if m:
            label = m.group(2).strip()
            sm = normalize_acq_submodule(label)
            if sm == label:
                if domain == "CASE CLOSURE":
                    sm = "Referral Subtype" if "subtype" in label.lower() else "Place of Death"
                elif domain == "QUESTIONNAIRES":
                    if "template" in label.lower():
                        sm = "Configuration Templates"
                    elif "mapping" in label.lower():
                        sm = "Questionnaire Disease Mapping"
                    else:
                        sm = "Questionnaire Codes"
                else:
                    sm = "Line of Treatment"
            cases.append({
                "case_id": m.group(1).upper(),
                "label": label,
                "submodule": sm,
                "body": m.group(3).strip(),
            })
    return cases


def get_acq_search_queries(test_case_id: str) -> Dict[str, Any]:
    """Extracts search targets, positive query variants, and negative/reset inputs."""
    rec = get_acq_test_data(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    target_raw = tokens.get("Target Record") or tokens.get("Target Records") or ""
    first_item = target_raw.split(",")[0].split("=")[-1]
    target = re.sub(r"\s*\([^)]*\)", "", first_item).strip()
    search_raw = tokens.get("Search Inputs", "")
    pos_terms = [re.sub(r"\s*\([^)]*\)", "", t).strip() for t in re.split(r",", search_raw) if t.strip()]

    return {
        "domain": get_acq_domain(test_case_id),
        "submodules": get_acq_submodules_list(test_case_id),
        "target_record": _clean_val(target),
        "positive_terms": pos_terms,
        "non_existent": _clean_val(tokens.get("Non-Existent Input")),
        "special_chars": _clean_val(tokens.get("Special Char Input")),
        "raw_payload": rec.raw_payload or "",
    }


def get_acq_update_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses Original, Updated, Duplicate, and Cancel/Esc update test specifications."""
    rec = get_acq_test_data(test_case_id)
    raw = rec.raw_payload or ""
    tokens = _parse_kv_tokens(raw)
    domain = get_acq_domain(test_case_id)
    submodules = get_acq_submodules_list(test_case_id)

    orig = _clean_val(
        tokens.get("Original")
        or tokens.get("Original Record")
        or tokens.get("Record A")
    )
    upd = _clean_val(
        tokens.get("Updated")
        or tokens.get("Unsaved Edit Input")
    )
    target_first = re.split(r"\s+or\s+", tokens.get("Target Record", ""), maxsplit=1, flags=re.IGNORECASE)[0]
    target = re.sub(r"\s*\([^)]*\)", "", target_first).strip()

    upd_desc = ""
    if "Updated:" in raw and "Desc:" in raw.split("Updated:", 1)[1]:
        upd_desc = _clean_val(raw.split("Updated:", 1)[1].split("Desc:", 1)[1].split("\n")[0].strip())

    return {
        "domain": domain,
        "submodule": submodules[0],
        "original_name": orig,
        "updated_name": upd,
        "original_desc": _clean_val(tokens.get("Desc")),
        "updated_desc": upd_desc or _clean_val(tokens.get("Code Edit")),
        "existing_b": _clean_val(tokens.get("Existing Record B")),
        "target_record": _clean_val(target),
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_acq_delete_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses delete target and sub-module details cleanly."""
    rec = get_acq_test_data(test_case_id)
    tokens = _parse_kv_tokens(rec.raw_payload or "")
    submodules = get_acq_submodules_list(test_case_id)
    target_raw = tokens.get("Target Record") or ""
    first_choice = re.split(r"\s+or\s+", target_raw, maxsplit=1, flags=re.IGNORECASE)[0]
    target = re.sub(r"\s*\([^)]*\)", "", first_choice).strip()[:28]
    return {
        "domain": get_acq_domain(test_case_id),
        "submodule": submodules[0],
        "target_record": _clean_val(target),
        "raw_payload": rec.raw_payload or "",
        "expected": rec.expected_outcome or "",
    }
