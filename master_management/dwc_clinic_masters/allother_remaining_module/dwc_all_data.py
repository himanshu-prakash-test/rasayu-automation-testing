"""
Unified DWC All Other Remaining Modules Test Data Adapter.
Encapsulates data loading strictly from 'CRUDmaster_dwc_all' sheet in:
- test_data/Rasayu_Test_Cases.xlsx
- test_data/Rasayu_Test_Data.xlsx
Zero hardcoding: all test scenarios, sub-modules, inputs, and expected results dynamically retrieved from Excel.
"""
import re
from typing import Dict, List, Any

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

DWC_ALL_SHEET = "CRUDmaster_dwc_all"


def get_dwc_all_test_data(test_case_id: str) -> TestDataRecord:
    """Fetch test data record for a given test case ID from CRUDmaster_dwc_all."""
    rec = get_test_data_by_id(test_case_id, sheet_name=DWC_ALL_SHEET)
    if rec is None:
        raise KeyError(f"Test Case ID '{test_case_id}' not found in Test Data sheet '{DWC_ALL_SHEET}'")
    return rec


def get_all_dwc_all_test_data() -> List[TestDataRecord]:
    """Fetch all test data records from CRUDmaster_dwc_all."""
    return get_test_data(sheet_name=DWC_ALL_SHEET)


def get_dwc_all_test_cases() -> List[TestCaseRecord]:
    """Fetch all test case records from CRUDmaster_dwc_all."""
    return get_test_cases(sheet_name=DWC_ALL_SHEET)


def get_dwc_all_test_case(test_case_id: str) -> TestCaseRecord:
    """Fetch a single TestCaseRecord from CRUDmaster_dwc_all."""
    for tc in get_dwc_all_test_cases():
        if tc.test_case_id == test_case_id:
            return tc
    raise KeyError(f"Test Case ID '{test_case_id}' not found in Test Cases sheet '{DWC_ALL_SHEET}'")


def extract_submodules_from_steps(test_case_id: str) -> List[str]:
    """
    Dynamically extracts target DWC sub-module names mentioned in the Excel Test Steps
    for the given test_case_id.
    """
    tc = get_dwc_all_test_case(test_case_id)
    steps = tc.test_steps or ""

    # Look for parenthesized lists of sub-modules, e.g., "(e.g., Physician Type, Report Type, or Line of Treatment)"
    # or "(Place of Death, Death : ..., ...)" or "on X, Y, and Z."
    candidates: List[str] = []

    # Pattern 1: "on <SubModule1>, <SubModule2>, and <SubModule3>" or "e.g., A, B, or C"
    eg_matches = re.findall(r"\(e\.g\.,\s*([^)]+)\)", steps)
    for m in eg_matches:
        cleaned = re.sub(r"\bor\b", ",", m)
        for part in cleaned.split(","):
            p = part.strip(" .")
            if p and not p.startswith('"') and not p.startswith("'"):
                candidates.append(p)

    if not candidates:
        # Pattern 2: parenthesized list after "sub-modules ("
        paren_matches = re.findall(r"sub-modules\s*\(([^)]+)\)", steps, re.IGNORECASE)
        for m in paren_matches:
            for part in m.split(","):
                p = part.strip(" .")
                if p:
                    candidates.append(p)

    if not candidates:
        # Pattern 3: "on <A>, <B>, and <C>."
        on_matches = re.findall(r"Open\s+'?\+?\s*Add Record'?\s+on\s+([^.\n]+)", steps, re.IGNORECASE)
        for m in on_matches:
            cleaned = re.sub(r"\band\b", ",", m)
            for part in cleaned.split(","):
                p = part.strip(" .")
                if p:
                    candidates.append(p)

    return candidates


def extract_example_inputs_from_steps(test_case_id: str) -> List[str]:
    """
    Dynamically extracts quoted example input values from Excel Test Steps
    (e.g., "Oncology Specialist", "CT Scan", "Home Care").
    """
    tc = get_dwc_all_test_case(test_case_id)
    steps = tc.test_steps or ""
    quoted = re.findall(r'"([^"]+)"', steps)
    return [q.strip() for q in quoted if q.strip()]


def get_create_payload_info(test_case_id: str) -> Dict[str, Any]:
    """
    Combines Test Case (CRUDmaster_dwc_all) and Test Data (CRUDmaster_dwc_all)
    dynamically for CREATE operations.
    """
    tc = get_dwc_all_test_case(test_case_id)
    td = get_dwc_all_test_data(test_case_id)

    submodules = extract_submodules_from_steps(test_case_id)
    example_inputs = extract_example_inputs_from_steps(test_case_id)

    return {
        "test_case_id": test_case_id,
        "scenario": tc.scenario,
        "test_steps": tc.test_steps,
        "expected_result": tc.expected_result,
        "td_feature": td.clinical_module,
        "td_payload": td.raw_payload,
        "td_parsed": td.parsed_payload,
        "td_expected": td.expected_outcome,
        "submodules": submodules,
        "example_inputs": example_inputs,
    }


def get_read_payload_info(test_case_id: str) -> Dict[str, Any]:
    """Combines Test Case and Test Data dynamically for READ operations."""
    tc = get_dwc_all_test_case(test_case_id)
    td = get_dwc_all_test_data(test_case_id)
    return {
        "test_case_id": test_case_id,
        "scenario": tc.scenario,
        "test_steps": tc.test_steps,
        "expected_result": tc.expected_result,
        "td_feature": td.clinical_module,
        "td_payload": td.raw_payload,
        "td_parsed": td.parsed_payload,
        "td_expected": td.expected_outcome,
        "submodules": extract_submodules_from_steps(test_case_id),
        "example_inputs": extract_example_inputs_from_steps(test_case_id),
    }


def get_update_payload_info(test_case_id: str) -> Dict[str, Any]:
    """Combines Test Case and Test Data dynamically for UPDATE operations."""
    tc = get_dwc_all_test_case(test_case_id)
    td = get_dwc_all_test_data(test_case_id)
    return {
        "test_case_id": test_case_id,
        "scenario": tc.scenario,
        "test_steps": tc.test_steps,
        "expected_result": tc.expected_result,
        "td_feature": td.clinical_module,
        "td_payload": td.raw_payload,
        "td_parsed": td.parsed_payload,
        "td_expected": td.expected_outcome,
        "submodules": extract_submodules_from_steps(test_case_id),
        "example_inputs": extract_example_inputs_from_steps(test_case_id),
    }


def get_delete_payload_info(test_case_id: str) -> Dict[str, Any]:
    """Combines Test Case and Test Data dynamically for DELETE operations."""
    tc = get_dwc_all_test_case(test_case_id)
    td = get_dwc_all_test_data(test_case_id)
    return {
        "test_case_id": test_case_id,
        "scenario": tc.scenario,
        "test_steps": tc.test_steps,
        "expected_result": tc.expected_result,
        "td_feature": td.clinical_module,
        "td_payload": td.raw_payload,
        "td_parsed": td.parsed_payload,
        "td_expected": td.expected_outcome,
        "submodules": extract_submodules_from_steps(test_case_id),
        "example_inputs": extract_example_inputs_from_steps(test_case_id),
    }
