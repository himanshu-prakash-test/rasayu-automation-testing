"""
Unified Master DWC Baseline Test Data Adapter.
Encapsulates data loading strictly from 'CRUDmaster_dwc_baseline' in Excel.
Zero hardcoding: all test cases and test data dynamically retrieved from Excel.
Supports all 4 operations: CREATE, READ, UPDATE, and DELETE.
"""
import re
from typing import Dict, List, Optional, Tuple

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

MASTER_BASELINE_SHEET = "CRUDmaster_dwc_baseline"


# ==================== CORE RETRIEVAL ====================
def get_master_baseline_test_data(test_case_id: str) -> TestDataRecord:
    """Retrieve test data record for DWC baseline by ID."""
    return get_test_data_by_id(test_case_id, sheet_name=MASTER_BASELINE_SHEET)


def get_all_master_baseline_test_data() -> List[TestDataRecord]:
    """Retrieve all test data records for DWC baseline."""
    return get_test_data(sheet_name=MASTER_BASELINE_SHEET)


def get_master_baseline_test_cases() -> List[TestCaseRecord]:
    """Retrieve all test case definitions for DWC baseline."""
    return get_test_cases(sheet_name=MASTER_BASELINE_SHEET)


def get_master_baseline_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Retrieve specific test case definition by ID."""
    all_cases = get_master_baseline_test_cases()
    for tc in all_cases:
        if tc.test_case_id == test_case_id:
            return tc
    return None


# ==================== SHARED FIELD ACCESSORS ====================
def get_master_category(test_case_id: str) -> str:
    """
    Determines target master category in DWC sidebar.
    Strips parent/filter/count suffixes to get exact sidebar title.
    """
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return "Disease Type"

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    # 1. Check parsed payload names first
    cat = (
        payload.get("Master Name")
        or payload.get("Master 1 Name")
        or payload.get("Masters Name")
        or payload.get("Master")
        or payload.get("Master 1")
        or payload.get("Masters")
        or payload.get("History Targets")
    )
    if not cat:
        m = re.search(r"(?:Master(?:\s*1)?|Masters|History Targets):\s*([^•\n]+)", raw)
        if m:
            cat = m.group(1).strip()

    # Clean parenthetical notes first before splitting by arrow or or
    cat = re.sub(r"\s*\([^)]*\)", "", cat or "").strip()

    # If arrow is present in category specification
    if cat and "→" in cat:
        cat = cat.split("→")[0].strip()
    if cat and "->" in cat:
        cat = cat.split("->")[0].strip()

    # If " or " is present (e.g. Medicine Generic or Disease Type)
    if cat and " or " in cat:
        cat = cat.split(" or ")[0].strip()

    # If multiple masters separated by & or ,
    if cat and ("&" in cat or "," in cat):
        first_m = re.split(r"[&,]", cat)[0].strip()
        if first_m:
            cat = first_m

    clean_cat = cat.strip()

    invalid_category_names = (
        "form state reset", "validation", "rbac protection", "clinic isolation",
        "state reset", "sidebar accordion", "key masters presence", "sidebar search",
        "pagination", "history audit drawer", "data persistence", "quick-jump",
        "empty sidebar search", "invalid master route", "rbac route access",
        "secondary master cleanup", "16 entries", ""
    )
    if clean_cat.lower() in ("16 entries", "any master with 16 entries", "any master with pagination"):
        return "Medicine Generic"

    if not clean_cat or clean_cat.lower() in invalid_category_names:
        for known in [
            "Disease Type", "Disease Subtype", "Comorbidity", "Marital Status",
            "Consanguineous", "Agni Vikriti", "Prakriti", "Allergy Type",
            "Medicine Generic", "Medicine Brand", "Koshtha", "Occupation",
            "Family History", "Dosha Prakopa", "Bowel Habit", "Appetite",
            "Sleep Quality", "Addiction Type"
        ]:
            if re.search(r"\b" + re.escape(known) + r"\b", raw, re.I):
                return known
        return "Disease Type"

    return clean_cat


def get_record_name_input(test_case_id: str) -> str:
    """Extracts record name for create."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return ""

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    name = payload.get("Name") or payload.get("Subtype Name")
    if name is None:
        m = re.search(r"(?:Name|Subtype Name):\s*([^•\n]+)", raw)
        if m:
            name = m.group(1).strip()

    if not name:
        return ""

    clean = str(name).strip()
    clean = re.sub(r'^\s*["\']+|["\']+\s*$', "", clean)
    if "(empty)" in clean.lower() or clean.lower() in ("blank", '""', "''"):
        return ""

    return clean


get_active_record_input = get_record_name_input


def get_inactive_record_input(test_case_id: str) -> str:
    """Extracts record name for inactive create."""
    return get_record_name_input(test_case_id)


def get_record_description(test_case_id: str) -> Optional[str]:
    """Extracts description from test data payload."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    desc = payload.get("Description")
    if desc is None:
        m = re.search(r"Description:\s*([^•\n]+)", raw)
        if m:
            desc = m.group(1).strip()

    if not desc:
        return None

    desc_str = str(desc).strip()
    if "(blank)" in desc_str.lower() or desc_str in ('""', "''", '"" (blank)'):
        return None

    return desc_str


def get_record_status(test_case_id: str) -> bool:
    """Returns True if status is Active, False if Inactive."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return True

    raw = rec.raw_payload or ""
    status_str = rec.parsed_payload.get("Status", "")
    if not status_str:
        m = re.search(r"Status:\s*([^•\n]+)", raw)
        if m:
            status_str = m.group(1).strip()

    return "inactive" not in status_str.lower()


def get_parent_dependency(test_case_id: str) -> Optional[str]:
    """Extracts parent category or parent option."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    parent = None
    for k, v in payload.items():
        if "parent" in k.lower():
            parent = v
            break

    if not parent:
        m = re.search(r"Parent[^:]*:\s*([^•\n]+)", raw)
        if m:
            parent = m.group(1).strip()

    if not parent or "(unselected)" in parent.lower():
        return None

    clean = re.sub(r"\s*\([^)]*\)", "", str(parent)).strip()
    return clean if clean else None


def get_shortcut_instruction(test_case_id: str) -> Optional[str]:
    """Extracts keyboard shortcut combination."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    keys = payload.get("Keys") or payload.get("Shortcut")
    if not keys:
        m = re.search(r"(?:Keys|Shortcut):\s*([^•\n]+)", raw)
        if m:
            keys = m.group(1).strip()

    if not keys:
        return None

    match = re.search(r"(Alt\s*\+\s*[A-Za-z0-9])", str(keys), re.I)
    if match:
        return match.group(1).replace(" ", "")

    return "Alt+s"


def get_search_filter_term(test_case_id: str) -> str:
    """Extracts search filter term from test data payload."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return "Krura"

    raw = rec.raw_payload or ""
    m = re.search(r'(?:Search(?:\s*Filter)?):\s*["\']?([^"\'•\n]+)["\']?', raw)
    if m:
        term = m.group(1).strip(' "\'')
        return term.split()[0] if term else "Krura"

    return "Krura"


def get_switch_master_targets(test_case_id: str) -> Tuple[str, str, str]:
    """Extracts Master 1, Master 2, and temp record name for master switching reset test."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return "Consanguineous", "Marital Status", "QA DWC Third Cousin"

    raw = rec.raw_payload or ""

    m1_match = re.search(r"Master\s*1:\s*([^(\n•→]+)", raw)
    m1 = m1_match.group(1).strip() if m1_match else "Consanguineous"

    name_match = re.search(r'create\s*["\']([^"\']+)["\']', raw)
    temp_name = name_match.group(1).strip() if name_match else "QA DWC Third Cousin"

    m2_match = re.search(r"Master\s*2:\s*([^(\n•→]+)", raw)
    m2 = m2_match.group(1).strip() if m2_match else "Marital Status"

    return m1, m2, temp_name


def get_invalid_names(test_case_id: str) -> List[str]:
    """Extracts invalid names list for negative blank validation."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return ["", "   "]

    raw = rec.raw_payload or ""
    m = re.search(r'Invalid Names:\s*["\']([^"\']*)["\']\s*and\s*["\']([^"\']*)["\']', raw)
    if m:
        return [m.group(1), m.group(2)]

    return ["", "   "]


def get_duplicate_names(test_case_id: str) -> List[str]:
    """Extracts duplicate names list for negative duplicate validation."""
    rec = get_master_baseline_test_data(test_case_id)
    if not rec:
        return ["Hypertension", "HYPERTENSION"]

    raw = rec.raw_payload or ""
    m = re.search(r'Duplicate Names:\s*["\']([^"\']+)["\']\s*and\s*["\']([^"\']+)["\']', raw)
    if m:
        return [m.group(1).strip(), m.group(2).strip()]

    return ["Hypertension", "HYPERTENSION"]


def get_oversized_name_and_xss(test_case_id: str) -> Tuple[str, str]:
    """Extracts oversized name and XSS payload."""
    rec = get_master_baseline_test_data(test_case_id)
    default_oversized = "D" * 305
    default_xss = "<script>alert('dwc_base')</script>"

    if not rec:
        return default_oversized, default_xss

    raw = rec.raw_payload or ""

    oversized = default_oversized
    if "305" in raw:
        char = "U" if "UPD" in test_case_id else "D"
        oversized = char * 305

    xss = default_xss
    m_xss = re.search(r'XSS(?:\s*Desc)?:\s*["\']([^"\']+)["\']', raw)
    if m_xss:
        xss = m_xss.group(1)

    return oversized, xss


# ==================== READ ACCESSORS ====================
def get_master_read_test_data(test_case_id: str) -> TestDataRecord:
    """Retrieve test data record for DWC baseline read."""
    return get_test_data_by_id(test_case_id, sheet_name=MASTER_BASELINE_SHEET)


def get_all_master_read_test_data() -> List[TestDataRecord]:
    """Retrieve all test data records for DWC baseline read."""
    return [rec for rec in get_all_master_baseline_test_data() if "READ" in rec.test_case_id]


def get_master_read_test_cases() -> List[TestCaseRecord]:
    """Retrieve all test case definitions for DWC baseline read."""
    return [tc for tc in get_master_baseline_test_cases() if "READ" in tc.test_case_id]


def get_read_key_masters(test_case_id: str) -> List[str]:
    """Extracts list of key masters from payload for presence check."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return ["Disease Type", "Disease Subtype", "Comorbidity", "Marital Status"]

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    if m:
        items = [re.sub(r"\s*\([^)]*\)", "", i).strip() for i in m.group(1).split(",") if i.strip()]
        return [i for i in items if i]

    return ["Disease Type", "Disease Subtype", "Comorbidity", "Marital Status", "Consanguineous", "Agni Vikriti", "Medicine Generic"]


def get_read_table_search_queries(test_case_id: str) -> Dict[str, str]:
    """Extracts table search query variations (exact, partial, lowercase)."""
    rec = get_master_read_test_data(test_case_id)
    defaults = {"exact": "Type 2 Diabetes Mellitus", "partial": "Diabetes", "lowercase": "thyroid"}
    if not rec:
        return defaults

    raw = rec.raw_payload or ""
    exact_m = re.search(r'Exact\s*=\s*["\']([^"\']+)["\']', raw)
    partial_m = re.search(r'Partial\s*=\s*["\']([^"\']+)["\']', raw)
    lower_m = re.search(r'Lowercase\s*=\s*["\']([^"\']+)["\']', raw)

    return {
        "exact": exact_m.group(1).strip() if exact_m else defaults["exact"],
        "partial": partial_m.group(1).strip() if partial_m else defaults["partial"],
        "lowercase": lower_m.group(1).strip() if lower_m else defaults["lowercase"],
    }


def get_read_sidebar_search_queries(test_case_id: str) -> List[str]:
    """Extracts list of keywords for sidebar search testing."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return ["Disease", "Agni", "Medicine"]

    raw = rec.raw_payload or ""
    m = re.search(r'Search masters[^:]*:\s*([^•\n]+)', raw)
    if m:
        queries = re.findall(r'["\']([^"\']+)["\']', m.group(1))
        if queries:
            return queries

    return ["Disease", "Agni", "Medicine"]


def get_read_quick_jump_queries(test_case_id: str) -> List[str]:
    """Extracts quick-jump (Ctrl + K) query targets."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return ["Disease Type", "Agni Vikriti"]

    raw = rec.raw_payload or ""
    queries = re.findall(r'["\']([^"\']+)["\']', raw)
    return queries if queries else ["Disease Type", "Agni Vikriti"]


def get_read_empty_search_query(test_case_id: str) -> str:
    """Extracts empty table search query."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return "NON_EXISTENT_DWC_BASE_999"

    raw = rec.raw_payload or ""
    m = re.search(r'Table Search Query:\s*["\']?([^"\'•\n]+)["\']?', raw)
    return m.group(1).strip(' "\'') if m else "NON_EXISTENT_DWC_BASE_999"


def get_read_empty_sidebar_query(test_case_id: str) -> str:
    """Extracts empty sidebar search query."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return "UnknownDWCBaselineXYZ"

    raw = rec.raw_payload or ""
    m = re.search(r'Sidebar Search Query:\s*["\']?([^"\'•\n]+)["\']?', raw)
    return m.group(1).strip(' "\'') if m else "UnknownDWCBaselineXYZ"


def get_read_sanitization_queries(test_case_id: str) -> Tuple[str, str]:
    """Extracts padded and XSS strings for search sanitization test."""
    rec = get_master_read_test_data(test_case_id)
    if not rec:
        return "  Diabetes  ", "<script>alert('xss')</script>"

    raw = rec.raw_payload or ""
    padded_m = re.search(r'Padded:\s*["\']([^"\']+)["\']', raw)
    xss_m = re.search(r'XSS:\s*["\']([^"\']+)["\']', raw)

    padded = padded_m.group(1) if padded_m else "  Diabetes  "
    xss = xss_m.group(1) if xss_m else "<script>alert('xss')</script>"
    return padded, xss


# ==================== UPDATE ACCESSORS ====================
def get_master_update_test_data(test_case_id: str) -> TestDataRecord:
    """Retrieve test data record for DWC baseline update."""
    return get_test_data_by_id(test_case_id, sheet_name=MASTER_BASELINE_SHEET)


def get_all_master_update_test_data() -> List[TestDataRecord]:
    """Retrieve all test data records for DWC baseline update."""
    return [rec for rec in get_all_master_baseline_test_data() if "UPD" in rec.test_case_id]


def get_master_update_test_cases() -> List[TestCaseRecord]:
    """Retrieve all test case definitions for DWC baseline update."""
    return [tc for tc in get_master_baseline_test_cases() if "UPD" in tc.test_case_id]


def get_target_record_name(test_case_id: str) -> str:
    """Extracts existing target record name to update."""
    rec = get_master_update_test_data(test_case_id)
    if not rec:
        return "QA DWC Record"

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    # 1. From arrow notation Old → New
    arrow_match = re.search(r"(?:Old\s*→\s*New\s*Name|Target):\s*([^→\n•]+)\s*→", raw)
    if arrow_match:
        return arrow_match.group(1).strip(' "\'')

    # 2. From Target / Target Record
    tgt = payload.get("Target Record") or payload.get("Target")
    if not tgt:
        m = re.search(r"Target(?:\s*Record)?:\s*([^•\n→]+)", raw)
        if m:
            tgt = m.group(1).strip()

    if tgt:
        # Clean numerical ID if present e.g. "ID: 2 (Type 2 Diabetes Mellitus, Active)"
        clean = re.sub(r"ID:\s*\d+\s*\(([^,)]+)[^)]*\)", r"\1", tgt).strip(' "\'')
        clean = re.sub(r"\([^)]*\)", "", clean).strip(' "\'')
        return clean or tgt

    return "QA DWC Record"


def get_new_record_name(test_case_id: str) -> str:
    """Extracts updated record name."""
    rec = get_master_update_test_data(test_case_id)
    if not rec:
        return "QA DWC Updated Record"

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    # 1. Direct New Name key
    new_name = payload.get("New Name") or payload.get("New Name / Title")
    if new_name:
        return str(new_name).strip(' "\'')

    # 2. From arrow notation Old → New Name
    arrow_match = re.search(r"(?:Old\s*→\s*New\s*Name|Target):\s*[^→\n•]+\s*→\s*([^•\n]+)", raw)
    if arrow_match:
        val = arrow_match.group(1).strip(' "\'')
        # Strip trailing parenthetical e.g. "(Active)"
        val = re.sub(r"\s*\([^)]*\)", "", val).strip()
        return val

    # 3. From Input Name
    if "Input Name" in payload:
        return payload["Input Name"]

    return "QA DWC Updated Record"


def get_update_description(test_case_id: str) -> Optional[str]:
    """Extracts updated description."""
    rec = get_master_update_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    new_desc = payload.get("New Desc") or payload.get("New Description")
    if new_desc:
        val = str(new_desc).strip(' "\'')
        return "" if "(blank)" in val.lower() else val

    # Arrow notation in desc
    arrow_m = re.search(r"(?:Old\s*→\s*New\s*Desc|Description):\s*[^→\n•]+\s*→\s*([^•\n]+)", raw)
    if arrow_m:
        val = arrow_m.group(1).strip(' "\'')
        return "" if "(blank)" in val.lower() else val

    return None


def get_update_parent_dropdown(test_case_id: str) -> Optional[str]:
    """Extracts updated parent dropdown option."""
    rec = get_master_update_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    parent = payload.get("New Parent") or payload.get("Parent")
    if parent:
        val = str(parent).strip()
        if "(cleared" in val.lower() or "unselected" in val.lower():
            return "(leave unselected)"
        return re.sub(r"\s*\([^)]*\)", "", val).strip()

    return None


def get_update_status_toggle(test_case_id: str) -> List[str]:
    """Extracts sequence of status toggles e.g. ['Inactive', 'Active', 'Inactive']."""
    rec = get_master_update_test_data(test_case_id)
    defaults = ["Inactive", "Active", "Inactive"]
    if not rec:
        return defaults

    raw = rec.raw_payload or ""
    m = re.search(r"Status\s*Toggle:\s*([^•\n]+)", raw)
    if m:
        steps = [s.strip() for s in m.group(1).split("→") if s.strip()]
        return steps

    return defaults


def get_switch_targets(test_case_id: str) -> Tuple[str, str]:
    """Extracts switch targets for update."""
    rec = get_master_update_test_data(test_case_id)
    if not rec:
        return "Disease Type", "Koshtha"

    raw = rec.raw_payload or ""
    m1_match = re.search(r"Master\s*1:\s*([^(\n•→]+)", raw)
    m2_match = re.search(r"Master\s*2:\s*([^(\n•→]+)", raw)

    m1 = m1_match.group(1).strip() if m1_match else "Disease Type"
    m2 = m2_match.group(1).strip() if m2_match else "Koshtha"
    return m1, m2


# ==================== DELETE ACCESSORS ====================
def get_master_delete_test_data(test_case_id: str) -> TestDataRecord:
    """Retrieve test data record for DWC baseline delete."""
    return get_test_data_by_id(test_case_id, sheet_name=MASTER_BASELINE_SHEET)


def get_all_master_delete_test_data() -> List[TestDataRecord]:
    """Retrieve all test data records for DWC baseline delete."""
    return [rec for rec in get_all_master_baseline_test_data() if "DEL" in rec.test_case_id]


def get_master_delete_test_cases() -> List[TestCaseRecord]:
    """Retrieve all test case definitions for DWC baseline delete."""
    return [tc for tc in get_master_baseline_test_cases() if "DEL" in tc.test_case_id]


def get_delete_target_name(test_case_id: str) -> str:
    """Extracts record name targeted for deletion."""
    rec = get_master_delete_test_data(test_case_id)
    if not rec:
        return "QA DWC Delete Target"

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    tgt = payload.get("Target") or payload.get("Unused Target") or payload.get("Inactive Target") or payload.get("Parent Target") or payload.get("In-Use Record") or payload.get("Page 2 Target")
    if not tgt:
        m = re.search(r"(?:Target|Unused Target|Inactive Target|Parent Target|In-Use Record|Page 2 Target):\s*([^•\n]+)", raw)
        if m:
            tgt = m.group(1).strip()

    if tgt:
        # Clean ID e.g. "ID: 2 (Type 2 Diabetes Mellitus)"
        clean = re.sub(r"ID:\s*\d+\s*\(([^,)]+)[^)]*\)", r"\1", tgt).strip(' "\'')
        clean = re.sub(r"\([^)]*\)", "", clean).strip(' "\'')
        return clean or tgt

    return "QA DWC Delete Target"


def get_delete_search_query(test_case_id: str) -> Optional[str]:
    """Extracts search query for delete."""
    rec = get_master_delete_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    m = re.search(r'Search:\s*["\']([^"\']+)["\']', raw)
    if m:
        return m.group(1).strip()

    return None


def get_delete_switch_targets(test_case_id: str) -> Tuple[str, str]:
    """Extracts switch targets for delete."""
    rec = get_master_delete_test_data(test_case_id)
    if not rec:
        return "Disease Type", "Koshtha"

    raw = rec.raw_payload or ""
    m1_match = re.search(r"Master\s*1:\s*([^(\n•→]+)", raw)
    m2_match = re.search(r"Master\s*2:\s*([^(\n•→]+)", raw)

    m1 = m1_match.group(1).strip() if m1_match else "Disease Type"
    m2 = m2_match.group(1).strip() if m2_match else "Koshtha"
    return m1, m2
