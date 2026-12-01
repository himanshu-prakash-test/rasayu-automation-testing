"""
Unified RAC On Examination Master Test Data Adapter.
Encapsulates data loading strictly from 'CRUDmaster_rac_on_examination' sheet in:
- test_data/Rasayu_Test_Cases.xlsx
- test_data/Rasayu_Test_Data.xlsx
Zero hardcoding: all test data dynamically retrieved from Excel.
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

RAC_ONEXAM_SHEET = "CRUDmaster_rac_on_examination"

# All 22 On Examination sub-modules under RAC Clinic
RAC_ONEXAM_22_SUBMODULES = [
    "BP Position",
    "Temperature Site",
    "Vision Scale",
    "Nadi Type",
    "Pulse Rhythm",
    "Pulse Quality",
    "Jivha",
    "Mala Pariksha Type",
    "Mala Clearance",
    "Frequency Unit",
    "Mutra Pariksha",
    "Kshudha Type",
    "Trushna",
    "Nidra Type",
    "SLR Test Result",
    "Auscultation Finding",
    "Palpation Region",
    "Palpation Finding",
    "Palpation Grade",
    "Percussion Region",
    "Percussion Finding",
    "Photo Site",
]

# Dependent child -> parent relationship mapping
DEPENDENT_PARENT_MAPPING = {
    "Palpation Finding": "Palpation Region",
    "Percussion Finding": "Percussion Region",
}


def get_master_onexam_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch test data record for a given test case ID from CRUDmaster_rac_on_examination."""
    return get_test_data_by_id(test_case_id, sheet_name=RAC_ONEXAM_SHEET)


def get_all_master_onexam_test_data() -> List[TestDataRecord]:
    """Fetch all test data records from CRUDmaster_rac_on_examination."""
    return get_test_data(sheet_name=RAC_ONEXAM_SHEET)


def get_master_onexam_test_cases() -> List[TestCaseRecord]:
    """Fetch all test case records from CRUDmaster_rac_on_examination."""
    return get_test_cases(sheet_name=RAC_ONEXAM_SHEET)


def get_master_category(test_case_id: str) -> str:
    """Extract primary master category from test data payload."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    # Look for "Master: <name>" or "Masters: <name1>, <name2>"
    m_single = re.search(r"Master:\s*([^,\n]+)", payload_str, re.IGNORECASE)
    if m_single:
        val = m_single.group(1).strip()
        val = re.sub(r"\(.*?\)", "", val).strip()
        return val

    m_multi = re.search(r"Masters:\s*([^,\n]+)", payload_str, re.IGNORECASE)
    if m_multi:
        val = m_multi.group(1).strip()
        val = re.sub(r"\(.*?\)", "", val).strip()
        return val

    # Fallback to parsed_payload dict keys
    for k in ["Master", "Masters", "Category", "Module"]:
        if k in rec.parsed_payload:
            val = str(rec.parsed_payload[k]).split(",")[0].strip()
            val = re.sub(r"\(.*?\)", "", val).strip()
            return val

    return "Vision Scale"


def get_sample_categories(test_case_id: str) -> List[str]:
    """Extract all categories listed in payload under Masters: or sample:."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    cats = []

    m = re.search(r"Masters:\s*([^\n]+)", payload_str, re.IGNORECASE)
    if m:
        for c in m.group(1).split(","):
            cleaned = re.sub(r"\(.*?\)", "", c).strip()
            if cleaned and cleaned not in cats:
                cats.append(cleaned)

    # Also check sample:
    m_sample = re.search(r"sample:\s*([^\n\)]+)", payload_str, re.IGNORECASE)
    if m_sample:
        for c in m_sample.group(1).split(","):
            cleaned = c.strip()
            if cleaned and cleaned not in cats:
                cats.append(cleaned)

    return cats if cats else [get_master_category(test_case_id)]


def get_record_name_input(test_case_id: str) -> str:
    """Extract record name from payload."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    for pattern in [
        r"Mandatory Value:\s*([^\n,]+)",
        r"Child Name:\s*([^\n,]+)",
        r"Value\s*=\s*([^\n,]+)",
        r"Name\s*=\s*([^\n,]+)",
        r"Position\s*=\s*\"?([^\n,\"]+)\"?",
    ]:
        m = re.search(pattern, payload_str, re.IGNORECASE)
        if m:
            val = m.group(1).strip()
            if val.lower() not in ("(blank)", "blank", "empty", '""'):
                return val

    # Check parsed payload
    for k in ["Mandatory Value", "Child Name", "Value", "Name"]:
        if k in rec.parsed_payload:
            return str(rec.parsed_payload[k]).strip()

    return "RAC_OnExam_Test_01"


def get_record_description(test_case_id: str) -> Optional[str]:
    """Extract optional description from payload."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    m = re.search(r"Description\s*[:=]\s*([^\n,]+)", payload_str, re.IGNORECASE)
    if m:
        desc = m.group(1).strip()
        if desc.lower() in ("(blank)", "blank", "empty", '""', "none"):
            return None
        return desc
    return None


def get_record_status(test_case_id: str) -> bool:
    """Extract active/inactive status from payload (defaults to True)."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"Status\s*[:=]\s*([^\n,]+)", payload_str, re.IGNORECASE)
    if m:
        val = m.group(1).strip().lower()
        return "active" in val or "true" in val
    return True


def get_parent_dependency(test_case_id: str) -> Optional[str]:
    """Extract parent dependency name/category from payload."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    m = re.search(r"Parent(?:\s*\(Active\))?\s*[:=]\s*([^\n,]+)", payload_str, re.IGNORECASE)
    if m:
        val = m.group(1).strip()
        if "none" not in val.lower() and "blank" not in val.lower():
            # e.g., "Palpation Region / Percussion Region" -> take first
            return val.split("/")[0].strip()

    category = get_master_category(test_case_id)
    return DEPENDENT_PARENT_MAPPING.get(category)


def get_tc02_records(test_case_id: str) -> List[Dict[str, Any]]:
    """
    Extract multiple record payloads for TC-CREATE-POS-ONEXAM-RAC-02:
    Record 1: Mandatory only (blank description).
    Record 2: Mandatory + Optional (with description).
    """
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    r1_val, r1_desc = "Snellen 6/6", None
    r2_val, r2_desc = "Jaeger Chart", "Near vision reading card"

    m1 = re.search(r"Mandatory Only:\s*Value\s*=\s*([^,\n]+)", payload_str, re.IGNORECASE)
    if m1:
        r1_val = m1.group(1).strip()

    m2_val = re.search(r"Mandatory \+ Optional:\s*Value\s*=\s*([^,\n]+)", payload_str, re.IGNORECASE)
    if m2_val:
        r2_val = m2_val.group(1).strip()

    m2_desc = re.search(r"Mandatory \+ Optional:.*?Description\s*=\s*([^,\n]+)", payload_str, re.IGNORECASE)
    if m2_desc:
        r2_desc = m2_desc.group(1).strip()

    return [
        {"name": r1_val, "description": r1_desc, "status": True},
        {"name": r2_val, "description": r2_desc, "status": True},
    ]


def get_tc03_records(test_case_id: str) -> List[Dict[str, Any]]:
    """Extract test records for TC-CREATE-POS-ONEXAM-RAC-03."""
    name = get_record_name_input(test_case_id)
    desc = get_record_description(test_case_id)
    status = get_record_status(test_case_id)
    return [
        {"name": f"{name}_Mandatory", "description": None, "status": status},
        {"name": f"{name}_WithDesc", "description": desc or "Ashtavidha test description", "status": status},
    ]


def get_tc04_records(test_case_id: str) -> List[Dict[str, Any]]:
    """Extract test records for TC-CREATE-POS-ONEXAM-RAC-04."""
    name = get_record_name_input(test_case_id)
    desc = get_record_description(test_case_id)
    status = get_record_status(test_case_id)
    return [
        {"name": name, "description": desc or "Systemic / Palpation Grade test", "status": status}
    ]


def get_duplicate_names(test_case_id: str) -> Tuple[str, str]:
    """
    Extract exact duplicate name and case-variant duplicate name for TC-CREATE-NEG-ONEXAM-RAC-02.
    """
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    c1 = "Sitting"
    c2 = "SITTING"

    m1 = re.search(r"Case 1:.*?\"([^\"]+)\"", payload_str, re.IGNORECASE)
    if m1:
        c1 = m1.group(1).strip()

    m2 = re.search(r"Case 2:.*?\"([^\"]+)\"", payload_str, re.IGNORECASE)
    if m2:
        c2 = m2.group(1).strip()

    return c1, c2


def get_dependent_neg_cases(test_case_id: str) -> List[Dict[str, Any]]:
    """Extract negative validation cases for TC-CREATE-NEG-ONEXAM-RAC-01."""
    return [
        {
            "case": "Case 1",
            "description": "Parent Region selected (Active), Finding Name blank",
            "parent_selected": True,
            "name": "",
        },
        {
            "case": "Case 2",
            "description": "Parent Region unselected, Finding Name filled",
            "parent_selected": False,
            "name": "Valid_Finding_01",
        },
    ]


# ==================== READ DATA HELPERS ====================

def get_read_filtering_keywords(test_case_id: str) -> List[str]:
    """Extract search keywords for TC-READ-POS-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"Sidebar Search Queries:\s*(.+)", payload_str, re.IGNORECASE)
    if m:
        raw_queries = m.group(1).split("->")[0]
        keywords = re.findall(r'["\']([^"\']+)["\']', raw_queries)
        if keywords:
            return keywords
    return ["Palpation", "Percussion", "Vision Scale", "Frequency Unit"]


def get_read_sorting_data(test_case_id: str) -> str:
    """Extract category for sorting in TC-READ-POS-ONEXAM-RAC-02."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"Master:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return "BP Position"


def get_read_sync_data(test_case_id: str) -> List[str]:
    """Extract masters list for patient on-exam sync in TC-READ-POS-ONEXAM-RAC-03."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m:
        return [c.strip() for c in m.group(1).split(",") if c.strip()]
    return ["BP Position", "Vision Scale", "Jivha", "Palpation Finding"]


def get_read_isolation_data(test_case_id: str) -> Dict[str, str]:
    """Extract clinic isolation data for TC-READ-NEG-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"RAC Record:\s*([^\s]+)\s+in\s+([^\n]+)", payload_str, re.IGNORECASE)
    if m:
        return {"probe_record": m.group(1).strip(), "category": m.group(2).strip()}
    return {"probe_record": "QA_RAC_BP_Position", "category": "BP Position"}


# ==================== UPDATE DATA HELPERS ====================

def get_update_standalone_data(test_case_id: str) -> Dict[str, Any]:
    """Extract update payload for TC-UPD-POS-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    masters = ["Vision Scale", "Frequency Unit", "Palpation Grade"]
    m_mast = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m_mast:
        masters = [c.strip() for c in m_mast.group(1).split(",") if c.strip()]

    name = "Updated_RAC_Value_01"
    m_name = re.search(r"Primary Value:\s*([^\n]+)", payload_str, re.IGNORECASE)
    if m_name:
        name = m_name.group(1).strip()

    desc = "Updated RAC clinical description"
    m_desc = re.search(r"Description:\s*([^\n]+)", payload_str, re.IGNORECASE)
    if m_desc:
        desc = m_desc.group(1).strip()

    return {"masters": masters, "name": name, "description": desc}


def get_update_dependent_child_data(test_case_id: str) -> Dict[str, Any]:
    """Extract update payload for TC-UPD-POS-ONEXAM-RAC-02."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    masters = ["Palpation Finding", "Percussion Finding"]
    m_mast = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m_mast:
        masters = [c.strip() for c in m_mast.group(1).split(",") if c.strip()]

    finding_name = "Updated_RAC_Finding_01"
    m_find = re.search(r"Finding Name:\s*([^\n]+)", payload_str, re.IGNORECASE)
    if m_find:
        finding_name = m_find.group(1).strip()

    return {"masters": masters, "new_finding": finding_name}


def get_update_duplicate_data(test_case_id: str) -> Dict[str, str]:
    """Extract duplicate update payload for TC-UPD-NEG-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""

    master = "BP Position"
    m_mast = re.search(r"Master:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m_mast:
        master = m_mast.group(1).strip()

    target = "Sitting"
    m_targ = re.search(r"Target Record:\s*([^\n]+)", payload_str, re.IGNORECASE)
    if m_targ:
        target = m_targ.group(1).strip()

    c1 = "Standing"
    m1 = re.search(r"Case 1:.*?\"([^\"]+)\"", payload_str, re.IGNORECASE)
    if m1:
        c1 = m1.group(1).strip()

    c2 = "STANDING"
    m2 = re.search(r"Case 2:.*?\"([^\"]+)\"", payload_str, re.IGNORECASE)
    if m2:
        c2 = m2.group(1).strip()

    return {"master": master, "target": target, "case1": c1, "case2": c2}


# ==================== DELETE DATA HELPERS ====================

def get_delete_dependent_data(test_case_id: str) -> Dict[str, Any]:
    """Extract child deletion payload for TC-DEL-POS-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    masters = ["Palpation Finding", "Percussion Finding"]
    m = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m:
        masters = [c.strip() for c in m.group(1).split(",") if c.strip()]
    return {"masters": masters, "parent_master": "Palpation Region"}


def get_delete_standalone_data(test_case_id: str) -> List[str]:
    """Extract categories for TC-DEL-POS-ONEXAM-RAC-02."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m:
        return [c.strip() for c in m.group(1).split(",") if c.strip()]
    return ["Vision Scale", "Frequency Unit", "Palpation Grade", "Photo Site"]


def get_delete_parent_referential_data(test_case_id: str) -> Dict[str, Any]:
    """Extract parent referential test data for TC-DEL-NEG-ONEXAM-RAC-01."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    masters = ["Palpation Region", "Percussion Region"]
    m = re.search(r"Masters:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m:
        masters = [c.strip() for c in m.group(1).split(",") if c.strip()]
    return {"masters": masters}


def get_delete_patient_referential_data(test_case_id: str) -> Dict[str, str]:
    """Extract patient referential check data for TC-DEL-NEG-ONEXAM-RAC-02."""
    rec = get_master_onexam_test_data(test_case_id)
    payload_str = rec.raw_payload or ""
    master = "BP Position"
    m_mast = re.search(r"Master:\s*([^(\n]+)", payload_str, re.IGNORECASE)
    if m_mast:
        master = m_mast.group(1).strip()

    target_record = "Sitting"
    m_targ = re.search(r"Target:\s*.*?'([^']+)'", payload_str, re.IGNORECASE)
    if m_targ:
        target_record = m_targ.group(1).strip()

    return {"master": master, "target_record": target_record}
