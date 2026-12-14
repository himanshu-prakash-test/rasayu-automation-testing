"""
Pytest integration hooks and helpers for Playwright HTML Reporter.
Connects pytest test lifecycle events to the HTML reporting engine.
"""

import json
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .html_reporter import PlaywrightHTMLReporter
from .models import TestCaseResult

try:
    from shared_tools.utils.env_config import is_sensitive_key, redact_sensitive_text
except ImportError:
    from utils.env_config import is_sensitive_key, redact_sensitive_text


def _extract_tc_id(item) -> str:
    """Extract Excel Test Case ID from markers, params, or function name."""
    # 1. From @pytest.mark.tc_id("...")
    marker = item.get_closest_marker("tc_id")
    if marker and marker.args:
        return str(marker.args[0])

    # 2. From parameterized callspec
    if hasattr(item, "callspec"):
        for param_val in item.callspec.params.values():
            if isinstance(param_val, dict) and "Test Case ID" in param_val:
                return str(param_val["Test Case ID"])

    # 3. From test name regex
    match = re.search(r"(TC(?:[-_][A-Za-z0-9]+)*?[-_]\d+)", item.name, re.IGNORECASE)
    if match:
        return match.group(1).upper().replace("_", "-")

    return "UNKNOWN"


def _extract_module_name(nodeid: str) -> str:
    """Determine friendly module name from nodeid path across all clinic modules."""
    n = nodeid.lower().replace("\\", "/")
    if "master_management" in n:
        clinic = "RAC" if "rac_clinic" in n else "DWC" if "dwc_clinic" in n else "Clinic"
        if "biochemical" in n or "bio_img" in n:
            return f"Master Management - {clinic} Biochemical & Imaging"
        if "procedure_cert" in n or "proc_cert_diet" in n:
            return f"Master Management - {clinic} Procedure, Certificates & Diet"
        if "ayurvedic_case-closure" in n or "ayu_cc_ques" in n:
            return f"Master Management - {clinic} Ayurvedic, Case Closure & Questionnaires"
        if "allother_remaining_module" in n:
            return f"Master Management - {clinic} All Other Remaining"
        if "icu_module" in n or "icu" in n:
            return f"Master Management - {clinic} ICU"
        if "onexam_module" in n or "on_exam" in n:
            return f"Master Management - {clinic} On Exam"
        if "visit_module" in n:
            return f"Master Management - {clinic} Visit"
        if "baseline_module" in n:
            return f"Master Management - {clinic} Baseline"
        return f"Master Management - {clinic}"
    if "transaction_management" in n:
        if "baseline_module" in n:
            return "Transaction - Baseline Visit"
        if "onexam_module" in n or "on_exam" in n:
            return "Transaction - On Exam"
        if "visit_module" in n:
            return "Transaction - Visit & Intervisit"
        return "Transaction Management"
    if "login" in n or "auth" in n:
        return "Authentication & Access"
    return "Clinical Portal Automation"


def _clean_failure_details(report) -> tuple[str, str]:
    """Extract clean error message and formatted stacktrace for failures and reruns."""
    is_failure_or_rerun = bool(getattr(report, "failed", False)) or getattr(report, "outcome", "") == "rerun"
    if not is_failure_or_rerun or not getattr(report, "longrepr", None):
        return "", ""

    longrepr_str = str(report.longrepr)
    error_msg = "Test Assertion / Execution Failure"

    for line in reversed(longrepr_str.splitlines()):
        line = line.strip()
        if not line:
            continue
        if "AssertionError:" in line:
            error_msg = line.split("AssertionError:", 1)[1].strip()
            break
        if line.startswith("E "):
            error_msg = line[2:].strip()
            break

    return redact_sensitive_text(error_msg), redact_sensitive_text(longrepr_str)


class PytestReporterPlugin:
    """
    Manages session-level test collection, FlakeGuard retry-attempt capture, and HTML/telemetry generation.
    """

    def __init__(self, suite_title: str = "Rasayu Clinical Portal Automation"):
        self.reporter = PlaywrightHTMLReporter(suite_title=suite_title)
        self.recorded_events: set[Tuple[str, int, str]] = set()
        self.attempt_events: Dict[str, List[Dict[str, Any]]] = {}

    def record_test(
        self,
        item,
        report,
        status: str,
        remarks: str = "",
        auto_id: str = "",
        screenshot_path: Optional[str] = None,
        duration: Optional[float] = None,
        description: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        stdout: Optional[str] = None,
        attempt: Optional[int] = None,
    ):
        """
        Records each execution attempt (including initial RERUN failures followed by retries)
        for HTML reporting and downstream FlakeGuard AI integration.
        """
        attempt_num = attempt if attempt is not None else (getattr(report, "rerun", 0) + 1)
        when_phase = getattr(report, "when", "call")
        event_key = (report.nodeid, attempt_num, when_phase)
        if event_key in self.recorded_events:
            return
        self.recorded_events.add(event_key)

        tc_id = _extract_tc_id(item)
        module_name = _extract_module_name(report.nodeid)
        error_msg, stacktrace = _clean_failure_details(report)
        dur = duration if duration is not None else getattr(report, "duration", 0.0)

        attempt_record: Dict[str, Any] = {
            "attempt": attempt_num,
            "when": when_phase,
            "status": status.upper(),
            "duration": round(float(dur or 0.0), 3),
            "error_message": error_msg,
            "stacktrace": stacktrace,
            "screenshot_path": screenshot_path,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        attempts_for_node = self.attempt_events.setdefault(report.nodeid, [])
        attempts_for_node.append(attempt_record)

        # Intermediate RERUN attempts are retained in attempt_events for FlakeGuard / retry remarks;
        # avoid double-counting intermediate attempts in final PASS/FAIL totals if a retry follows.
        if status.upper() == "RERUN":
            return

        # Extract markers
        markers = [
            m.name for m in item.iter_markers()
            if m.name not in ("tc_id", "parametrize", "usefixtures")
        ]

        # Extract docstring if present and not provided
        if not description:
            description = item.obj.__doc__.strip() if getattr(item, "obj", None) and item.obj.__doc__ else ""

        # Extract parameters if not provided (redacting secrets/tokens)
        if parameters is None and hasattr(item, "callspec"):
            parameters = {}
            for k, v in item.callspec.params.items():
                if isinstance(v, dict):
                    for subk, subv in v.items():
                        if subv is not None and str(subv).strip() != "":
                            val_str = str(subv)
                            parameters[str(subk)] = "***REDACTED***" if is_sensitive_key(str(subk)) else redact_sensitive_text(val_str)
                else:
                    val_str = str(v)
                    parameters[str(k)] = "***REDACTED***" if is_sensitive_key(str(k)) else redact_sensitive_text(val_str)

        # Extract captured stdout / logs if not provided (redacting sensitive strings)
        if stdout is None and hasattr(report, "sections"):
            sec_lines = []
            for sec_name, sec_content in report.sections:
                if sec_content and sec_content.strip():
                    sec_lines.append(f"[{sec_name}]\n{redact_sensitive_text(sec_content.strip())}")
            stdout = "\n\n".join(sec_lines) if sec_lines else ""

        prior_failures = [a for a in attempts_for_node[:-1] if a["status"] in ("RERUN", "FAIL")]
        if prior_failures and status.upper() == "PASS":
            first_err = prior_failures[0].get("error_message") or "Initial failure before retry"
            retry_note = f"FLAKY PASS on attempt #{attempt_num} (recovered after {len(prior_failures)} failed attempt(s): {first_err})"
            remarks = f"{remarks}; {retry_note}".strip("; ") if remarks else retry_note
            retry_trace = "\n\n".join(
                f"[Attempt #{a['attempt']} {a['status']}] {a['error_message']}\n{a['stacktrace']}".strip()
                for a in prior_failures
            )
            stdout = f"{stdout}\n\n[Retry Attempt History]\n{retry_trace}".strip() if stdout else f"[Retry Attempt History]\n{retry_trace}"

        result = TestCaseResult(
            nodeid=report.nodeid,
            name=item.name,
            tc_id=tc_id,
            status=status,
            duration=dur,
            module_name=module_name,
            description=description or "",
            error_message=error_msg,
            stacktrace=stacktrace,
            screenshot_path=screenshot_path,
            remarks=remarks,
            auto_id=auto_id,
            markers=markers,
            parameters=parameters or {},
            stdout=stdout or "",
            attempt=attempt_num,
            retry_history=list(attempts_for_node),
        )
        # Replace any earlier entry for same nodeid (e.g. call failure followed by teardown error preserves latest state cleanly)
        self.reporter.results = [r for r in self.reporter.results if r.nodeid != report.nodeid]
        self.reporter.add_result(result)

    def build_flakeguard_telemetry(self) -> Dict[str, Any]:
        """Builds structured FlakeGuard AI JSON telemetry capturing every test and retry attempt."""
        tests_payload = []
        flaky_count = 0
        for nodeid, attempts in self.attempt_events.items():
            final_attempt = attempts[-1]
            had_rerun = any(a["status"] == "RERUN" for a in attempts)
            is_flaky = had_rerun and final_attempt["status"] == "PASS"
            if is_flaky:
                flaky_count += 1
            tests_payload.append({
                "nodeid": nodeid,
                "final_status": final_attempt["status"],
                "flaky": is_flaky,
                "total_attempts": len(attempts),
                "retry_count": max(0, len(attempts) - 1),
                "attempts": attempts,
            })
        return {
            "suite_title": self.reporter.suite_title,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_tests": len(tests_payload),
            "flaky_tests": flaky_count,
            "tests": tests_payload,
        }

    def write_flakeguard_telemetry(self, output_dir: Optional[str] = None) -> str:
        """Writes structured FlakeGuard telemetry JSON alongside HTML/JUnit reports."""
        target_dir = output_dir or self.reporter.output_dir
        os.makedirs(target_dir, exist_ok=True)
        out_path = os.path.join(target_dir, "flakeguard_telemetry.json")
        payload = self.build_flakeguard_telemetry()
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        return out_path

    def finalize_report(self, filename_prefix: Optional[str] = None) -> str:
        """Generate HTML report + FlakeGuard telemetry on session finish and print status."""
        self.write_flakeguard_telemetry()
        report_path = self.reporter.generate_report(filename_prefix=filename_prefix)
        try:
            print(f"\n{'=' * 65}")
            print(f"  📊 PLAYWRIGHT HTML REPORT GENERATED SUCCESSFULLY")
            print(f"  File: {report_path}")
            print(f"{'=' * 65}\n")
        except Exception:
            print(f"\n{'=' * 65}\n  PLAYWRIGHT HTML REPORT GENERATED SUCCESSFULLY\n  File: {report_path}\n{'=' * 65}\n")
        return report_path
