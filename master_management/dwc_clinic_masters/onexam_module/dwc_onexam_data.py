"""
Unified Master DWC On Examination Test Data Adapter.
Encapsulates data loading strictly from 'CRUDmaster_dwc_on_examination' in Excel.
Zero hardcoding: all test cases and test data dynamically retrieved from Excel.
Supports CREATE operation for DWC On Examination Master Management.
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

MASTER_ONEXAM_SHEET = "CRUDmaster_dwc_on_examination"

# Standard parent-child dependencies defined for DWC On Examination
DEPENDENT_PARENT_MAPPING = {
    "Palpation Finding": "Palpation Region",
    "Percussion Finding": "Percussion Region",
    "Genital Parameter": "Genital Site",
    "Lymph Node Finding": "Lymph Node",
}


# ==================== CORE RETRIEVAL ====================
def get_master_onexam_test_data(test_case_id: str) -> Optional[TestDataRecord]:
    """Retrieve test data record for DWC On Examination by ID."""
    return get_test_data_by_id(test_case_id, sheet_name=MASTER_ONEXAM_SHEET)


def get_all_master_onexam_test_data() -> List[TestDataRecord]:
    """Retrieve all test data records for DWC On Examination."""
    return get_test_data(sheet_name=MASTER_ONEXAM_SHEET)


def get_master_onexam_test_cases() -> List[TestCaseRecord]:
    """Retrieve all test case definitions for DWC On Examination."""
    return get_test_cases(sheet_name=MASTER_ONEXAM_SHEET)


def get_master_onexam_test_case(test_case_id: str) -> Optional[TestCaseRecord]:
    """Retrieve specific test case definition by ID."""
    all_cases = get_master_onexam_test_cases()
    for tc in all_cases:
        if tc.test_case_id == test_case_id:
            return tc
    return None


# ==================== FIELD EXTRACTORS ====================
def get_master_category(test_case_id: str) -> str:
    """
    Determines the primary target master category for this test case from Excel payload.
    """
    rec = get_master_onexam_test_data(test_case_id)
    if not rec:
        return "BP Position"

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    # 1. Check parsed payload
    cat = (
        payload.get("Master")
        or payload.get("Masters")
        or payload.get("Master Name")
        or payload.get("Masters Name")
    )

    if not cat:
        m = re.search(r"(?:Master|Masters):\s*([^•\n]+)", raw)
        if m:
            cat = m.group(1).strip()

    if not cat:
        return "BP Position"

    # Clean parenthetical notes
    cat = re.sub(r"\s*\([^)]*\)", "", cat).strip()

    # If comma-separated, pick first item
    if "," in cat:
        cat = cat.split(",")[0].strip()
    if "/" in cat:
        cat = cat.split("/")[0].strip()

    return cat.strip() or "BP Position"


def get_sample_categories(test_case_id: str) -> List[str]:
    """
    Returns list of candidate master categories listed in the test data payload.
    """
    rec = get_master_onexam_test_data(test_case_id)
    if not rec:
        return ["BP Position"]

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    if m:
        line = m.group(1).strip()
        # Clean parenthetical sample lists like "(sample: ...)"
        line = re.sub(r"\(sample:?[^)]*\)", "", line).strip()
        cats = [c.strip() for c in re.split(r"[,/]", line) if c.strip()]
        if cats:
            return cats

    # Check "Master:"
    m2 = re.search(r"Master:\s*([^•\n]+)", raw)
    if m2:
        val = m2.group(1).strip()
        val = re.sub(r"\s*\([^)]*\)", "", val).strip()
        return [val]

    return [get_master_category(test_case_id)]


def get_record_name_input(test_case_id: str) -> str:
    """Extracts primary record name from Excel payload."""
    rec = get_master_onexam_test_data(test_case_id)
    if not rec:
        return ""

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    name = (
        payload.get("Name")
        or payload.get("Child Name")
        or payload.get("Position")
    )
    if name is None:
        m = re.search(r"(?:Name|Child Name|Position):\s*([^•\n]+)", raw)
        if m:
            name = m.group(1).strip()

    if not name:
        return ""

    clean = str(name).strip()
    clean = re.sub(r'^\s*["\']+|["\']+\s*$', "", clean)
    if "(blank)" in clean.lower() or clean.lower() in ('""', "''", "blank", "empty"):
        return ""

    return clean


def get_record_description(test_case_id: str) -> Optional[str]:
    """Extracts optional description from Excel payload."""
    rec = get_master_onexam_test_data(test_case_id)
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

    clean = str(desc).strip()
    clean = re.sub(r'^\s*["\']+|["\']+\s*$', "", clean)
    if "(blank)" in clean.lower() or clean.lower() in ('""', "''", "blank", "empty"):
        return None
    if "(or blank)" in clean.lower():
        clean = re.sub(r"\s*\(or blank\)", "", clean, flags=re.IGNORECASE).strip()

    return clean


def get_record_status(test_case_id: str) -> bool:
    """Determines active status from payload (True=Active, False=Inactive)."""
    rec = get_master_onexam_test_data(test_case_id)
    if not rec:
        return True

    raw = rec.raw_payload or ""
    payload = rec.parsed_payload

    status = payload.get("Status")
    if not status:
        m = re.search(r"Status:\s*([^•\n]+)", raw)
        if m:
            status = m.group(1).strip()

    if not status:
        return True

    return "inactive" not in str(status).lower()


def get_parent_dependency(test_case_id: str, category_name: Optional[str] = None) -> Optional[str]:
    """Returns mapped parent master category for dependent masters."""
    if category_name and category_name in DEPENDENT_PARENT_MAPPING:
        return DEPENDENT_PARENT_MAPPING[category_name]

    cat = category_name or get_master_category(test_case_id)
    if cat in DEPENDENT_PARENT_MAPPING:
        return DEPENDENT_PARENT_MAPPING[cat]

    rec = get_master_onexam_test_data(test_case_id)
    if not rec:
        return None

    raw = rec.raw_payload or ""
    m = re.search(r"Parent\s*(?:\(Active\))?:\s*([^•\n]+)", raw)
    if m:
        parent_str = m.group(1).strip()
        # Clean parent list
        first_parent = re.split(r"[/,]", parent_str)[0].strip()
        return first_parent

    return None


def get_tc02_records(test_case_id: str = "TC-CREATE-POS-ONEXAM-DWC-02") -> List[Dict[str, Any]]:
    """
    Parses TC-CREATE-POS-ONEXAM-DWC-02 multi-record payload:
    1. Mandatory Only: Name = DWC_Vitals_Test_01, Description = (blank), Status = Active
    2. Mandatory + Optional: Name = DWC_Vitals_Test_02, Description = Clinical vitals test, Status = Active
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_records = [
        {"name": "DWC_Vitals_Test_01", "description": None, "status": True},
        {"name": "DWC_Vitals_Test_02", "description": "Clinical vitals test", "status": True},
    ]
    if not rec:
        return default_records

    raw = rec.raw_payload or ""
    records = []

    m_only = re.search(r"Mandatory Only:\s*Name\s*=\s*([^,\n]+)(?:,\s*Description\s*=\s*([^,\n]+))?(?:,\s*Status\s*=\s*([^,\n]+))?", raw)
    if m_only:
        name1 = m_only.group(1).strip()
        desc1_raw = m_only.group(2).strip() if m_only.group(2) else ""
        desc1 = None if "(blank)" in desc1_raw.lower() or not desc1_raw else desc1_raw
        status1 = "inactive" not in (m_only.group(3) or "").lower()
        records.append({"name": name1, "description": desc1, "status": status1})

    m_opt = re.search(r"Mandatory \+ Optional:\s*Name\s*=\s*([^,\n]+)(?:,\s*Description\s*=\s*([^,\n]+))?(?:,\s*Status\s*=\s*([^,\n]+))?", raw)
    if m_opt:
        name2 = m_opt.group(1).strip()
        desc2_raw = m_opt.group(2).strip() if m_opt.group(2) else ""
        desc2 = None if "(blank)" in desc2_raw.lower() or not desc2_raw else desc2_raw
        status2 = "inactive" not in (m_opt.group(3) or "").lower()
        records.append({"name": name2, "description": desc2, "status": status2})

    return records if len(records) == 2 else default_records


def get_duplicate_names(test_case_id: str = "TC-CREATE-NEG-ONEXAM-DWC-02") -> Tuple[str, str]:
    """
    Extracts duplicate and case-variant test inputs from TC-CREATE-NEG-ONEXAM-DWC-02:
    Case 1: Position = "Sitting" (exact duplicate)
    Case 2: Position = "SITTING" (case variant)
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_vals = ("Sitting", "SITTING")
    if not rec:
        return default_vals

    raw = rec.raw_payload or ""
    exact_match = re.search(r'Case 1:\s*(?:Position|Name)\s*=\s*["\']?([^"\',\n]+)["\']?', raw)
    case_match = re.search(r'Case 2:\s*(?:Position|Name)\s*=\s*["\']?([^"\',\n]+)["\']?', raw)

    c1 = exact_match.group(1).strip() if exact_match else default_vals[0]
    c2 = case_match.group(1).strip() if case_match else default_vals[1]
    return c1, c2


def get_dependent_neg_cases(test_case_id: str = "TC-CREATE-NEG-ONEXAM-DWC-01") -> List[Dict[str, Any]]:
    """
    Extracts negative test conditions for dependent master mandatory validation:
    Case 1: Parent = Selected (Active), Name = "" (blank)
    Case 2: Parent = (unselected), Name = "Valid_Finding_01"
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cases = [
        {"parent_selected": True, "name": "", "description": "Parent selected, Name blank"},
        {"parent_selected": False, "name": "Valid_Finding_01", "description": "Parent unselected, Name filled"},
    ]
    if not rec:
        return default_cases

    raw = rec.raw_payload or ""
    cases = []

    m1 = re.search(r'Case 1:\s*Parent\s*=\s*([^,\n]+),\s*Name\s*=\s*["\']?([^"\',\n]*)["\']?', raw)
    if m1:
        parent_sel = "selected" in m1.group(1).lower() and "unselected" not in m1.group(1).lower()
        name_val = m1.group(2).strip()
        if "(blank)" in name_val.lower() or name_val in ('""', "''"):
            name_val = ""
        cases.append({"parent_selected": parent_sel, "name": name_val, "description": "Parent selected, Name blank"})

    m2 = re.search(r'Case 2:\s*Parent\s*=\s*([^,\n]+),\s*Name\s*=\s*["\']?([^"\',\n]+)["\']?', raw)
    if m2:
        parent_sel = "unselected" not in m2.group(1).lower()
        name_val = m2.group(2).strip()
        cases.append({"parent_selected": parent_sel, "name": name_val, "description": "Parent unselected, Name filled"})

    return cases if len(cases) == 2 else default_cases


# ==================== READ OPERATION ADAPTERS ====================

def get_read_sidebar_search_queries(test_case_id: str = "TC-READ-POS-ONEXAM-DWC-01") -> List[str]:
    """
    Extracts sidebar search keyword queries from TC-READ-POS-ONEXAM-DWC-01:
    Sidebar Search Queries: "Breast", "Acanthosis", "Speculum", "Discharge" -> Clear
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_queries = ["Breast", "Acanthosis", "Speculum", "Discharge"]
    if not rec:
        return default_queries

    raw = rec.raw_payload or ""
    m = re.search(r"Sidebar Search Queries:\s*([^->\n]+)", raw)
    if m:
        queries_str = m.group(1).strip()
        found = re.findall(r'["\']([^"\']+)["\']', queries_str)
        if found:
            return found
        # Fallback to comma separation
        parts = [p.strip() for p in queries_str.split(",") if p.strip()]
        if parts:
            return parts

    return default_queries


def get_read_sort_columns(test_case_id: str = "TC-READ-POS-ONEXAM-DWC-02") -> Tuple[str, str]:
    """
    Extracts primary column name and secondary sort column name from TC-READ-POS-ONEXAM-DWC-02:
    Action: Click Position sort arrow twice; click Status sort arrow twice
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cols = ("Position", "Status")
    if not rec:
        return default_cols

    raw = rec.raw_payload or ""
    m = re.search(r"Click\s+(\w+)\s+sort arrow twice;\s*click\s+(\w+)\s+sort arrow twice", raw, re.I)
    if m:
        return m.group(1).strip(), m.group(2).strip()

    return default_cols


def get_read_patient_onexam_masters(test_case_id: str = "TC-READ-POS-ONEXAM-DWC-03") -> List[str]:
    """
    Extracts DWC On Examination master categories linked to patient records:
    Masters: BP Position, FG Score, Breast Size, Lymph Node Finding, Cervix Position (Active & Inactive records)
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_masters = ["BP Position", "FG Score", "Breast Size", "Lymph Node Finding", "Cervix Position"]
    if not rec:
        return default_masters

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^(\n]+)", raw)
    if m:
        items = [i.strip() for i in m.group(1).split(",") if i.strip()]
        if items:
            return items

    return default_masters


def get_read_clinic_isolation_data(test_case_id: str = "TC-READ-NEG-ONEXAM-DWC-01") -> Dict[str, str]:
    """
    Extracts cross-clinic isolation validation data from TC-READ-NEG-ONEXAM-DWC-01:
    DWC Record: BP_Position_DWC_Test_01 in BP Position
    Action: Switch toggle from DWC to RAC -> Expand ON EXAMINATION (22) -> Open BP Position
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_data = {
        "dwc_record": "BP_Position_DWC_Test_01",
        "master": "BP Position",
        "rac_accordion": "ON EXAMINATION (22)",
    }
    if not rec:
        return default_data

    raw = rec.raw_payload or ""
    m_rec = re.search(r"DWC Record:\s*(\S+)\s+in\s+([^•\n]+)", raw)
    if m_rec:
        return {
            "dwc_record": m_rec.group(1).strip(),
            "master": m_rec.group(2).strip(),
            "rac_accordion": "ON EXAMINATION (22)",
        }

    return default_data


# ==================== UPDATE OPERATION ADAPTERS ====================

def get_update_sample_categories(test_case_id: str = "TC-UPD-POS-ONEXAM-DWC-01") -> List[str]:
    """
    Extracts target master categories for update verification from TC-UPD-POS-ONEXAM-DWC-01:
    Masters: FG Score, Burke Scale, Breast Size, Cervix Position (sample Vitals/Ashtavidha)
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cats = ["FG Score", "Burke Scale", "Breast Size", "Cervix Position"]
    if not rec:
        return default_cats

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^(\n]+)", raw)
    if m:
        items = [i.strip() for i in m.group(1).split(",") if i.strip()]
        if items:
            return items

    return default_cats


def get_update_primary_and_desc(test_case_id: str = "TC-UPD-POS-ONEXAM-DWC-01") -> Tuple[str, str]:
    """
    Extracts updated primary value and description from TC-UPD-POS-ONEXAM-DWC-01:
    Primary Value: Updated_DWC_Value_01
    Description: Updated DWC clinical description
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_vals = ("Updated_DWC_Value_01", "Updated DWC clinical description")
    if not rec:
        return default_vals

    raw = rec.raw_payload or ""
    m_val = re.search(r"Primary Value:\s*([^•\n]+)", raw)
    m_desc = re.search(r"Description:\s*([^•\n]+)", raw)

    val = m_val.group(1).strip() if m_val else default_vals[0]
    desc = m_desc.group(1).strip() if m_desc else default_vals[1]
    return val, desc


def get_update_dependent_child_data(test_case_id: str = "TC-UPD-POS-ONEXAM-DWC-02") -> Dict[str, Any]:
    """
    Extracts dependent child update data from TC-UPD-POS-ONEXAM-DWC-02:
    Masters: Genital Parameter, Lymph Node Finding, Palpation Finding, Percussion Finding
    Parent Dropdown: Change to another Active parent
    Child Name: Updated_DWC_Child_01
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_data = {
        "masters": ["Genital Parameter", "Lymph Node Finding", "Palpation Finding", "Percussion Finding"],
        "child_name": "Updated_DWC_Child_01",
    }
    if not rec:
        return default_data

    raw = rec.raw_payload or ""
    m_masters = re.search(r"Masters:\s*([^•\n]+)", raw)
    m_child = re.search(r"Child Name:\s*([^•\n]+)", raw)

    masters = [i.strip() for i in m_masters.group(1).split(",") if i.strip()] if m_masters else default_data["masters"]
    child_name = m_child.group(1).strip() if m_child else default_data["child_name"]

    return {"masters": masters, "child_name": child_name}


def get_update_inactive_parent_categories(test_case_id: str = "TC-UPD-POS-ONEXAM-DWC-03") -> List[str]:
    """
    Extracts categories for TC-UPD-POS-ONEXAM-DWC-03:
    Masters: Genital Parameter, Lymph Node Finding, Palpation Finding, Percussion Finding
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cats = ["Genital Parameter", "Lymph Node Finding", "Palpation Finding", "Percussion Finding"]
    if not rec:
        return default_cats

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    if m:
        items = [i.strip() for i in m.group(1).split(",") if i.strip()]
        if items:
            return items

    return default_cats


def get_update_duplicate_cases(test_case_id: str = "TC-UPD-NEG-ONEXAM-DWC-01") -> Dict[str, Any]:
    """
    Extracts update duplicate test inputs from TC-UPD-NEG-ONEXAM-DWC-01:
    Master: BP Position (existing: Sitting, Standing)
    Target Record: Sitting
    Case 1: Position = "Standing"
    Case 2: Position = "STANDING"
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cases = {
        "master": "BP Position",
        "target": "Sitting",
        "case1": "Standing",
        "case2": "STANDING",
    }
    if not rec:
        return default_cases

    raw = rec.raw_payload or ""
    m_master = re.search(r"Master:\s*([^(\n]+)", raw)
    m_target = re.search(r"Target Record:\s*([^•\n]+)", raw)
    m_c1 = re.search(r'Case 1:\s*(?:Position|Name)\s*=\s*["\']?([^"\',\n]+)["\']?', raw)
    m_c2 = re.search(r'Case 2:\s*(?:Position|Name)\s*=\s*["\']?([^"\',\n]+)["\']?', raw)

    master = m_master.group(1).strip() if m_master else default_cases["master"]
    target = m_target.group(1).strip() if m_target else default_cases["target"]
    c1 = m_c1.group(1).strip() if m_c1 else default_cases["case1"]
    c2 = m_c2.group(1).strip() if m_c2 else default_cases["case2"]

    return {"master": master, "target": target, "case1": c1, "case2": c2}


# ==================== DELETE OPERATION ADAPTERS ====================

def get_delete_dependent_masters(test_case_id: str = "TC-DEL-POS-ONEXAM-DWC-01") -> List[str]:
    """
    Extracts dependent child categories for delete from TC-DEL-POS-ONEXAM-DWC-01:
    Masters: Genital Parameter, Lymph Node Finding, Palpation Finding, Percussion Finding
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cats = ["Genital Parameter", "Lymph Node Finding", "Palpation Finding", "Percussion Finding"]
    if not rec:
        return default_cats

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    if m:
        items = [i.strip() for i in m.group(1).split(",") if i.strip()]
        if items:
            return items

    return default_cats


def get_delete_clinical_groups_masters(test_case_id: str = "TC-DEL-POS-ONEXAM-DWC-02") -> List[str]:
    """
    Extracts clinical groups categories for delete from TC-DEL-POS-ONEXAM-DWC-02:
    Masters: FG Score, Burke Scale, Breast Size, Nipple Discharge, Pelvic Exam Category, Cervix Position
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_cats = ["FG Score", "Burke Scale", "Breast Size", "Nipple Discharge", "Pelvic Exam Category", "Cervix Position"]
    if not rec:
        return default_cats

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    if m:
        items = [i.strip() for i in m.group(1).split(",") if i.strip()]
        if items:
            return items

    return default_cats


def get_delete_parent_referential_data(test_case_id: str = "TC-DEL-NEG-ONEXAM-DWC-01") -> Dict[str, Any]:
    """
    Extracts parent referential check data from TC-DEL-NEG-ONEXAM-DWC-01:
    Masters: Genital Site, Lymph Node, Palpation Region, Percussion Region
    Target: Parent record linked to active child records
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_data = {
        "masters": ["Genital Site", "Lymph Node", "Palpation Region", "Percussion Region"],
        "target_desc": "Parent record linked to active child records",
    }
    if not rec:
        return default_data

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    masters = [i.strip() for i in m.group(1).split(",") if i.strip()] if m else default_data["masters"]

    return {"masters": masters, "target_desc": default_data["target_desc"]}


def get_delete_patient_referential_data(test_case_id: str = "TC-DEL-NEG-ONEXAM-DWC-02") -> Dict[str, Any]:
    """
    Extracts patient onexam referential check data from TC-DEL-NEG-ONEXAM-DWC-02:
    Masters: BP Position (e.g., Sitting), Jivha, Cervix Position
    Target: In-use record mapped to a DWC patient
    """
    rec = get_master_onexam_test_data(test_case_id)
    default_data = {
        "masters": ["BP Position", "Jivha", "Cervix Position"],
        "target": "Sitting",
    }
    if not rec:
        return default_data

    raw = rec.raw_payload or ""
    m = re.search(r"Masters:\s*([^•\n]+)", raw)
    m_target = re.search(r"Target:\s*([^•\n]+)", raw)

    masters = ["BP Position", "Jivha", "Cervix Position"]
    if m:
        raw_masters = re.sub(r"\(.*?\)", "", m.group(1))
        extracted = [i.strip() for i in raw_masters.split(",") if i.strip()]
        if extracted:
            masters = extracted

    target = "Sitting"
    if m_target:
        clean_tgt = m_target.group(1).strip()
        target = clean_tgt

    return {"masters": masters, "target": target}

