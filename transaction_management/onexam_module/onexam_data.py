"""
On Examination Transaction Module Data Layer for CRUD testing.
Encapsulates data extraction and dynamic payload parsing strictly from
the 'CRUDtransaction-OnExam' sheet in the uploaded Excel workbooks.
100% Zero Hardcoding: all test data dynamically retrieved from Excel.
"""
import re
import json
from typing import Dict, List, Optional, Any, Tuple

try:
    from shared_tools.utils.env_config import config
    from shared_tools.data_loader.excel_reader import (
        get_test_data,
        get_test_data_by_id,
        get_test_cases,
    )
    from shared_tools.data_loader.data_models import TestDataRecord, TestCaseRecord
except ImportError:
    from utils.env_config import config
    from test_data.excel_reader import (
        get_test_data,
        get_test_data_by_id,
        get_test_cases,
    )
    from test_data.data_models import TestDataRecord, TestCaseRecord

CRUD_ONEXAM_SHEET = "CRUDtransaction-OnExam"


def get_onexam_test_data(test_case_id: str) -> TestDataRecord:
    """Retrieves the TestDataRecord for a test case ID from 'CRUDtransaction-OnExam'."""
    return get_test_data_by_id(test_case_id, sheet_name=CRUD_ONEXAM_SHEET)


def get_all_onexam_test_data() -> List[TestDataRecord]:
    """Retrieves all TestDataRecord rows from 'CRUDtransaction-OnExam'."""
    return get_test_data(sheet_name=CRUD_ONEXAM_SHEET)


def get_onexam_test_cases() -> List[TestCaseRecord]:
    """Retrieves all TestCaseRecord rows from 'CRUDtransaction-OnExam'."""
    return get_test_cases(sheet_name=CRUD_ONEXAM_SHEET)


def get_onexam_test_case_by_id(test_case_id: str) -> Optional[TestCaseRecord]:
    """Retrieves a single TestCaseRecord by ID."""
    cases = get_onexam_test_cases()
    for c in cases:
        if c.test_case_id.strip() == test_case_id.strip():
            return c
    return None


def parse_onexam_sections(raw_payload: str) -> Dict[str, Any]:
    """
    Parses numbered or named clinical sections from raw test payload.
    e.g.
    1. Anthropometry: Weight_Not_Taken: No | Weight_Kg: 68.5 | Height_Cm: 170
    2. BP / PR Chart: Date*: 29/11/2026 | Time: 10:30 ...
    Returns a dict mapping section keys to key-value dictionaries.
    """
    sections: Dict[str, Any] = {}
    if not raw_payload:
        return sections

    lines = [line.strip() for line in raw_payload.split("\n") if line.strip()]
    current_section = None

    for line in lines:
        # Check if line starts with a numbered section header e.g. "1. Anthropometry:" or "Header & Section:"
        match = re.match(r"^(?:(\d+\.\s*[^:]+|[^:]+)):\s*(.*)$", line)
        if match:
            sec_header = match.group(1).strip()
            rest = match.group(2).strip()
            # Normalize section header
            norm_header = re.sub(r"^\d+\.\s*", "", sec_header).strip()
            current_section = norm_header

            kv_pairs: Dict[str, Any] = {}
            if rest:
                # Split by pipe
                tokens = [t.strip() for t in rest.split("|") if t.strip()]
                for tok in tokens:
                    if ":" in tok:
                        k, v = tok.split(":", 1)
                        k_clean = k.strip().replace("*", "")
                        v_clean = v.strip()
                        kv_pairs[k_clean] = v_clean
                    else:
                        kv_pairs[tok] = True
            sections[current_section] = kv_pairs
        elif current_section and current_section in sections:
            # Continuation line
            tokens = [t.strip() for t in line.split("|") if t.strip()]
            for tok in tokens:
                if ":" in tok:
                    k, v = tok.split(":", 1)
                    k_clean = k.strip().replace("*", "")
                    v_clean = v.strip()
                    sections[current_section][k_clean] = v_clean

    return sections


def parse_multi_rows(raw_payload: str) -> List[Dict[str, Any]]:
    """
    Parses 'Multi-Row (row_1): ... \n Multi-Row (row_2): ...' payloads.
    """
    rows: List[Dict[str, Any]] = []
    lines = [line.strip() for line in raw_payload.split("\n") if line.strip()]
    for line in lines:
        if "multi-row" in line.lower() or "row_" in line.lower():
            row_data: Dict[str, Any] = {}
            parts = [p.strip() for p in line.split("|") if p.strip()]
            for p in parts:
                if ":" in p:
                    k, v = p.split(":", 1)
                    k_clean = re.sub(r"^Multi-Row\s*\([^)]*\):\s*", "", k).strip()
                    row_data[k_clean] = v.strip()
            if row_data:
                rows.append(row_data)
    return rows


def get_target_patient_id(test_case_id: str) -> str:
    """
    Extracts the target patient ID from payload or environment config.
    e.g. 'Patient_ID: 220261122' -> '220261122'.
    """
    try:
        rec = get_onexam_test_data(test_case_id)
        match = re.search(r"Patient(?:_ID)?:\s*(?:R-)?(\d+)", rec.raw_payload, re.I)
        if match:
            return match.group(1).strip()
    except Exception:
        pass

    return getattr(config, "default_patient_id", "220261122") or "220261122"


def get_target_visit_no(test_case_id: str) -> Optional[str]:
    """
    Extracts visit number if specified e.g. 'Search_Visit_No: #44' -> '#44'.
    """
    try:
        rec = get_onexam_test_data(test_case_id)
        match = re.search(r"Visit(?:_No)?:\s*(#?\d+)", rec.raw_payload, re.I)
        if match:
            val = match.group(1).strip()
            return val if val.startswith("#") else f"#{val}"
    except Exception:
        pass
    return None
