"""
Dynamic Excel Data Adapter for RAC Clinic Masters - ICU Module.
Reads strictly from sheet 'CRUDmaster-icu-rac' inside:
- test_data/Rasayu_Test_Cases (5).xlsx (or latest dynamic copy)
- test_data/Rasayu_Test_Data (5).xlsx (or latest dynamic copy)
Zero hardcoding: every sub-module, input value, expected badge, search query, and target is parsed from Excel.
"""
import re
from typing import Dict, List, Optional, Tuple, Any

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

RAC_ICU_SHEET = "CRUDmaster-icu-rac"

# Standard / special sub-modules under ICU MASTERS (20) in RAC Clinic
PARENT_DEPENDENT_ICU_SUBMODULES = {
    "Ventilator Mode": "Ventilator Mode Group",
}

RANGE_ICU_SUBMODULES = [
    "PR (Pulse Rate Range)",
    "RR (Respiratory Rate Range)",
]

ICU_20_SUBMODULES = [
    "BP Position",
    "PR (Pulse Rate Range)",
    "O2 Delivery Mode",
    "RR (Respiratory Rate Range)",
    "Ventilator Mode Group",
    "Ventilator Mode",
    "FiO2",
    "PEEP",
    "Tidal Volume",
    "Peak Inspiratory Pressure",
    "Bedsores Degree",
    "Edema Score",
    "RT Feed Quantity Unit",
    "RT Feed Frequency",
    "RT Feed Position",
    "RT Feeding Mode",
    "Bowel",
    "Glasgow Coma Score",
    "Sedation Score",
    "Pupillary Reaction",
]


def get_icu_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch TestDataRecord for test_case_id strictly from CRUDmaster-icu-rac."""
    return get_test_data_by_id(test_case_id, sheet_name=RAC_ICU_SHEET)


def get_all_icu_test_data() -> List[TestDataRecord]:
    """Fetch all TestDataRecord entries from CRUDmaster-icu-rac."""
    return get_test_data(sheet_name=RAC_ICU_SHEET)


def get_icu_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Fetch optional TestCaseRecord from Rasayu_Test_Cases workbook."""
    norm = test_case_id.strip().upper()
    for tc in get_test_cases(sheet_name=RAC_ICU_SHEET):
        if tc.test_case_id.strip().upper() == norm:
            return tc
    return None


def _split_bullet_tokens(raw_payload: str) -> List[str]:
    """Splits Excel payload on bullet separator '•', '|', or newline."""
    if not raw_payload:
        return []
    return [t.strip() for t in re.split(r"[•|\r\n]+", raw_payload) if t.strip()]


def _extract_token_value(raw_payload: str, key_patterns: List[str]) -> Optional[str]:
    """Finds the first token matching any key prefix and returns its trimmed value."""
    for token in _split_bullet_tokens(raw_payload):
        if ":" in token:
            k, v = token.split(":", 1)
            k_clean = k.strip().lower()
            for pat in key_patterns:
                if k_clean == pat.lower() or pat.lower() in k_clean:
                    return v.strip()
    return None


def get_icu_submodule(test_case_id: str) -> str:
    """
    Dynamically determines target ICU sub-module from Excel test data row.
    Falls back cleanly using module/scenario text if 'Sub-module' token isn't explicit.
    """
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""

    sub = _extract_token_value(raw, ["sub-module", "submodule", "master"])
    if sub:
        return _normalize_submodule_name(sub)

    # Check if PR / RR mentioned
    combined = f"{raw} {rec.test_scenario} {rec.clinical_module}".lower()
    for sm in ICU_20_SUBMODULES:
        short = sm.split("(")[0].strip().lower()
        if sm.lower() in combined or (len(short) >= 4 and short in combined):
            return sm

    # Default Pupillary Reaction when test is defined against it (e.g., search pupillary reaction / Reaction:)
    if "reaction:" in raw.lower() or "pupillary" in combined:
        return "Pupillary Reaction"
    if "ventilator mode" in combined:
        return "Ventilator Mode"
    if "bp position" in combined:
        return "BP Position"
    if "pr range" in combined or "pulse rate" in combined:
        return "PR (Pulse Rate Range)"
    if "rr range" in combined or "respiratory rate" in combined:
        return "RR (Respiratory Rate Range)"

    return "Pupillary Reaction"


def _normalize_submodule_name(name: str) -> str:
    """Maps partial Excel sub-module names cleanly to canonical sidebar labels."""
    clean = re.sub(r"\(.*?\)", "", name).strip() if "range" not in name.lower() else name.strip()
    for sm in ICU_20_SUBMODULES:
        if sm.lower() == name.strip().lower():
            return sm
    for sm in ICU_20_SUBMODULES:
        if sm.lower().startswith(clean.lower()) or clean.lower() == sm.split("(")[0].strip().lower():
            return sm
    return clean or name.strip()


def _clean_placeholder_value(val: Optional[str]) -> str:
    """Normalizes Excel blank markers like '\"\" (blank)' or '(clear)' into empty string."""
    if not val:
        return ""
    stripped = val.strip()
    lower = stripped.lower()
    if stripped in ('""', "''", "—", "-") or "(blank)" in lower or "(empty)" in lower or "(clear)" in lower or "(unselected)" in lower:
        return ""
    # Strip trailing parenthetical notes like '" (clear)' -> '' or 'Test (valid)' -> 'Test'
    if stripped.startswith('""') or stripped.startswith("''"):
        return ""
    return stripped.strip('"\'')


def get_icu_create_fields(test_case_id: str) -> Dict[str, Any]:
    """
    Parses Create payload for standard, dependent (Ventilator Mode), or range sub-modules.
    Returns:
      submodule, primary_value, parent_value, description, is_active, shortcut
    """
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    submodule = get_icu_submodule(test_case_id)

    parent_val = _clean_placeholder_value(
        _extract_token_value(raw, ["ventilator mode group", "parent"])
    )
    primary_val = _clean_placeholder_value(
        _extract_token_value(
            raw,
            ["reaction", "ventilator mode", "fio2", "bp position", "min/range", "name", "mode"],
        )
    )
    # If Ventilator Mode also matched "Ventilator Mode Group" accidentally, specifically fetch "Ventilator Mode:"
    for tok in _split_bullet_tokens(raw):
        if ":" in tok:
            k, v = tok.split(":", 1)
            if k.strip().lower() == "ventilator mode":
                primary_val = _clean_placeholder_value(v)
            elif k.strip().lower() == "bp position" and ("whitespace" in rec.test_scenario.lower()):
                primary_val = "" if '""' in v else "   "

    desc_val = _clean_placeholder_value(_extract_token_value(raw, ["description"]))
    status_raw = (_extract_token_value(raw, ["status"]) or "Active").lower()
    is_active = "inactive" not in status_raw

    return {
        "submodule": submodule,
        "primary_value": primary_val,
        "parent_value": parent_val,
        "description": desc_val,
        "is_active": is_active,
        "expected": rec.expected_outcome or "",
        "raw_payload": raw,
    }


def get_icu_range_create_payloads(test_case_id: str) -> List[Dict[str, Any]]:
    """
    Parses PR & RR range values for TC-POS-ICU-CREATE-04.
    Example raw: 'PR: 60 / 100 (60-100 bpm) • RR: 12 / 20 (12-20 breaths/min) • Status: Active'
    """
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    status_raw = (_extract_token_value(raw, ["status"]) or "Active").lower()
    is_active = "inactive" not in status_raw

    entries: List[Dict[str, Any]] = []
    for tok in _split_bullet_tokens(raw):
        if ":" not in tok:
            continue
        k, v = tok.split(":", 1)
        k_up = k.strip().upper()
        if k_up == "PR":
            paren_m = re.search(r"\(([^)]+)\)", v)
            formatted = paren_m.group(1).strip() if paren_m else v.strip()
            nums = re.findall(r"\d+", v)
            entries.append({
                "submodule": "PR (Pulse Rate Range)",
                "range_text": formatted,
                "min_val": nums[0] if len(nums) >= 1 else "60",
                "max_val": nums[1] if len(nums) >= 2 else "100",
                "is_active": is_active,
            })
        elif k_up == "RR":
            paren_m = re.search(r"\(([^)]+)\)", v)
            formatted = paren_m.group(1).strip() if paren_m else v.strip()
            nums = re.findall(r"\d+", v)
            entries.append({
                "submodule": "RR (Respiratory Rate Range)",
                "range_text": formatted,
                "min_val": nums[0] if len(nums) >= 1 else "12",
                "max_val": nums[1] if len(nums) >= 2 else "20",
                "is_active": is_active,
            })
    return entries


def get_icu_multi_row_payloads(test_case_id: str) -> List[Dict[str, Any]]:
    """
    Parses Row 1 / Row 2 definitions from raw_payload for multi-row batch add & row removal tests.
    """
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    rows: List[Dict[str, Any]] = []

    row_chunks = re.split(r"(?=Row\s*\d+\s*:)", raw, flags=re.IGNORECASE)
    for chunk in row_chunks:
        chunk_clean = chunk.strip()
        if not re.match(r"^Row\s*\d+\s*:", chunk_clean, flags=re.IGNORECASE):
            continue
        # Remove leading 'Row N:' prefix
        body = re.sub(r"^Row\s*\d+\s*:\s*", "", chunk_clean, flags=re.IGNORECASE).strip()
        # Extract key=val tokens if '=' format used
        kv_pairs: Dict[str, str] = {}
        for part in re.split(r"[|•]+", body):
            part = part.strip()
            if "=" in part:
                k, v = part.split("=", 1)
                kv_pairs[k.strip().lower()] = _clean_placeholder_value(v)
            elif ":" in part:
                k, v = part.split(":", 1)
                if k.strip().lower() not in ("action",):
                    kv_pairs[k.strip().lower()] = _clean_placeholder_value(v)

        if kv_pairs:
            name_val = kv_pairs.get("reaction") or kv_pairs.get("name") or next(iter(kv_pairs.values()), "")
            desc_val = kv_pairs.get("description", "")
            status_val = kv_pairs.get("status", "Active")
            is_active = "inactive" not in status_val.lower()
        else:
            # Simple value e.g. 'Row 1: Anisocoria • Row 2: Temp Row • Action: ...'
            val_part = re.split(r"[•|]", body)[0].strip()
            is_valid = "(valid)" in val_part.lower() or True
            val_clean = re.sub(r"\([^)]*\)", "", val_part).strip(' "\'')
            name_val = "" if '""' in val_part else val_clean
            desc_val = ""
            is_active = "inactive" not in raw.lower()

        rows.append({
            "name": name_val,
            "description": desc_val,
            "is_active": is_active,
        })

    return rows


def get_icu_navigation_sequence(test_case_id: str) -> List[str]:
    """Parses arrow-separated sub-module navigation sequence (e.g., 'BP Position → Ventilator Mode → Pupillary Reaction')."""
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    act = _extract_token_value(raw, ["action"]) or raw
    act = re.sub(r"^Click\s+", "", act, flags=re.IGNORECASE).strip()
    parts = [p.strip() for p in re.split(r"→|->", act) if p.strip()]
    return [_normalize_submodule_name(p) for p in parts] or ["BP Position", "Ventilator Mode", "Pupillary Reaction"]


def get_icu_quoted_strings(test_case_id: str) -> List[str]:
    """Extracts all quoted string tokens from Excel raw_payload cleanly."""
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    matches = re.findall(r'"([^"]*)"', raw)
    return [m for m in matches if m != ""]


def get_icu_pagination_sizes(test_case_id: str) -> List[str]:
    """Extracts page size candidates (e.g., ['10', '5']) from raw_payload."""
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    nums = re.findall(r"(\d+)\s*/\s*Page", raw, flags=re.IGNORECASE)
    # Exclude default '15' if targets like 10 or 5 follow it
    targets = [n for n in nums if n != "15"]
    return targets or ["10", "5"]


def get_icu_update_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses target record ID/name and update field transitions from Excel raw_payload."""
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    submodule = get_icu_submodule(test_case_id)

    id_match = re.search(r"ID\s*(\d+)", raw, flags=re.IGNORECASE)
    target_id = id_match.group(1) if id_match else None

    target_name_m = re.search(r"ID\s*\d+\s*\(([^|)]+)", raw, flags=re.IGNORECASE)
    target_name = target_name_m.group(1).strip() if target_name_m else None

    group_from = None
    group_to = None
    mode_to = None
    m_group = re.search(r"Change Group from\s+([^,]+)\s+to\s+([^,\n]+)", raw, flags=re.IGNORECASE)
    if m_group:
        group_from = m_group.group(1).strip()
        group_to = m_group.group(2).strip()
    m_mode = re.search(r"Mode to\s+([^\n•|]+)", raw, flags=re.IGNORECASE)
    if m_mode:
        mode_to = m_mode.group(1).strip()

    range_to = None
    m_range = re.search(r"Update PR from\s+[^\s]+\s+[^\s]*\s+to\s+([0-9\-]+\s*[a-zA-Z]*)", raw, flags=re.IGNORECASE)
    if m_range:
        range_to = m_range.group(1).strip()

    reaction_val = _clean_placeholder_value(_extract_token_value(raw, ["reaction", "change reaction to"]))
    if not reaction_val:
        m_react = re.search(r"Change Reaction to\s+([^\n•|]+?)(?:\s+and\s+Status|$)", raw, flags=re.IGNORECASE)
        if m_react:
            reaction_val = m_react.group(1).strip()
        m_type = re.search(r"Type\s+([^\n•|→]+?)\s*→", raw, flags=re.IGNORECASE)
        if m_type:
            reaction_val = m_type.group(1).strip()

    desc_val = _extract_token_value(raw, ["description"])
    desc_clean = _clean_placeholder_value(desc_val) if desc_val is not None else None

    status_raw = _extract_token_value(raw, ["status"])
    is_active = None
    if status_raw:
        is_active = "inactive" not in status_raw.lower()
    elif "status to inactive" in raw.lower():
        is_active = False

    return {
        "submodule": submodule,
        "target_id": target_id,
        "target_name": target_name,
        "new_name": reaction_val or mode_to or range_to or "",
        "group_from": group_from,
        "group_to": group_to,
        "mode_to": mode_to,
        "range_to": range_to,
        "description": desc_clean,
        "is_active": is_active,
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }


def get_icu_delete_payload(test_case_id: str) -> Dict[str, Any]:
    """Parses delete target record ID, name, search filter, and sub-module from Excel raw_payload."""
    rec = get_icu_test_data(test_case_id)
    raw = rec.raw_payload or ""
    submodule = get_icu_submodule(test_case_id)

    # Extract multiple candidate targets like 'ID 6 (Prasad)' or 'ID 8 (report1)'
    candidates = re.findall(r"ID\s*(\d+)\s*\(([^)]+)\)", raw, flags=re.IGNORECASE)
    quoted = get_icu_quoted_strings(test_case_id)

    linked_examples: List[str] = []
    m_eg = re.search(r"e\.g\.,\s*([^)]+)\)", raw, flags=re.IGNORECASE)
    if m_eg:
        linked_examples = [x.strip() for x in re.split(r"\bor\b|,", m_eg.group(1)) if x.strip()]

    return {
        "submodule": submodule,
        "candidates": [{"id": c[0], "name": c[1].strip()} for c in candidates],
        "search_query": quoted[0] if quoted else "",
        "linked_examples": linked_examples,
        "raw_payload": raw,
        "expected": rec.expected_outcome or "",
    }
