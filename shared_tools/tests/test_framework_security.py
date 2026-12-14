"""
Offline unit tests verifying Rasayu framework security, auth validation,
secret redaction, Chromium hardening defaults, Excel discovery, and CI option behavior.
Run explicitly via: python -m pytest shared_tools/tests -v --strict-markers -o addopts=""
"""
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import conftest as root_conftest
from shared_tools.auth.login_page import LoginPage
from shared_tools.base.base_page import BasePage
from shared_tools.data_loader.excel_reader import DATA_EXCEL_PATH, CASES_EXCEL_PATH, get_all_sheet_names
from shared_tools.reporter.hooks import PytestReporterPlugin
from shared_tools.utils import env_config
from shared_tools.utils.logger import get_logger


def test_env_config_secure_defaults(monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "UNIT_USER")
    monkeypatch.setenv("ADMIN_PASSWORD", "UnitSecret123")
    monkeypatch.delenv("IGNORE_HTTPS_ERRORS", raising=False)
    monkeypatch.delenv("CHROMIUM_NO_SANDBOX", raising=False)
    monkeypatch.delenv("CHROMIUM_DISABLE_DEV_SHM_USAGE", raising=False)

    cfg = env_config.load_env()
    assert cfg.ignore_https_errors is False
    assert cfg.chromium_no_sandbox is False
    assert cfg.chromium_disable_dev_shm_usage is False
    assert cfg.is_headless is True


def test_secret_redaction_for_sso_url_and_password(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "SuperSecret99!")
    raw_url = "https://rasayu-stg.corecotechnologies.com/login?sso_code=abc123token&next=/patients"
    sanitized = env_config.sanitize_url_for_log(raw_url)
    assert "abc123token" not in sanitized
    assert "sso_code=REDACTED" in sanitized
    assert "next=%2Fpatients" in sanitized

    leaked = "Error with Bearer eyJhbGciOi.payload.sig and password SuperSecret99! on ?sso_code=xyz sessionid=sess99"
    cleaned = env_config.redact_sensitive_text(leaked)
    assert "SuperSecret99!" not in cleaned
    assert "eyJhbGciOi" not in cleaned
    assert "xyz" not in cleaned
    assert "sess99" not in cleaned
    assert "sso_code=REDACTED" in cleaned

    # Logger filter scrubs sensitive strings automatically
    test_logger = get_logger("SecretFilterCheck")
    captured = []
    stream_handler = test_logger.logger.handlers[0]
    orig_emit = stream_handler.emit
    monkeypatch.setattr(stream_handler, "emit", lambda rec: captured.append(rec.getMessage()))
    try:
        test_logger.info("Token Bearer tok123 and password SuperSecret99! with ?sso_code=abc")
    finally:
        monkeypatch.setattr(stream_handler, "emit", orig_emit)
    assert captured and "SuperSecret99!" not in captured[0] and "tok123" not in captured[0] and "abc" not in captured[0]


def test_chromium_launch_args_hardened_across_platforms(monkeypatch):
    monkeypatch.setattr(root_conftest, "config", SimpleNamespace(
        chromium_no_sandbox=False,
        chromium_disable_dev_shm_usage=False,
    ))
    monkeypatch.setattr(sys, "platform", "linux")
    args_headless = root_conftest._get_chromium_launch_args(is_headless=True)
    assert "--disable-web-security" not in args_headless
    assert "--no-sandbox" not in args_headless
    assert "--disable-setuid-sandbox" not in args_headless
    assert "--disable-gpu" in args_headless

    args_headed = root_conftest._get_chromium_launch_args(is_headless=False)
    assert "--start-maximized" in args_headed
    assert "--no-sandbox" not in args_headed

    # Explicit opt-in only
    monkeypatch.setattr(root_conftest, "config", SimpleNamespace(
        chromium_no_sandbox=True,
        chromium_disable_dev_shm_usage=True,
    ))
    args_opt_in = root_conftest._get_chromium_launch_args(is_headless=True)
    assert "--no-sandbox" in args_opt_in
    assert "--disable-dev-shm-usage" in args_opt_in
    assert "--disable-web-security" not in args_opt_in


def test_session_cache_validation_rejects_expired_corrupt_and_env_mismatch(tmp_path, monkeypatch):
    auth_file = tmp_path / "session_storage_state.json"
    meta_file = tmp_path / "session_meta.json"
    monkeypatch.setattr(root_conftest, "SESSION_AUTH_FILE", auth_file)
    monkeypatch.setattr(root_conftest, "SESSION_META_FILE", meta_file)
    monkeypatch.setattr(root_conftest, "config", SimpleNamespace(
        base_url="http://example.test/admin/",
        main_app_url="https://app.example.test",
        admin_username="ADMIN",
    ))

    # 1. Valid fresh state
    auth_file.write_text(json.dumps({"cookies": [{"name": "sid", "value": "x"}], "origins": []}), encoding="utf-8")
    meta_file.write_text(json.dumps(root_conftest._current_auth_fingerprint()), encoding="utf-8")
    assert root_conftest._is_cached_auth_file_usable() is True

    # 2. Mismatched environment URL invalidates cache
    meta_file.write_text(json.dumps({"base_url": "http://other.test/admin", "main_app_url": "https://app.example.test", "user_hash": "0"}), encoding="utf-8")
    assert root_conftest._is_cached_auth_file_usable() is False

    # 3. Corrupted JSON invalidates cache
    meta_file.write_text(json.dumps(root_conftest._current_auth_fingerprint()), encoding="utf-8")
    auth_file.write_text("{corrupt", encoding="utf-8")
    assert root_conftest._is_cached_auth_file_usable() is False

    # 4. Expired mtime (> 2h) invalidates cache
    auth_file.write_text(json.dumps({"cookies": [{"name": "sid", "value": "x"}], "origins": []}), encoding="utf-8")
    expired_time = time.time() - (root_conftest.SESSION_TTL_SECONDS + 10)
    os.utime(auth_file, (expired_time, expired_time))
    assert root_conftest._is_cached_auth_file_usable() is False


def test_is_main_app_authenticated_requires_api_and_ui():
    def _build_page(url, form_visible, ui_visible, api_status, api_ok):
        page = MagicMock()
        page.url = url

        form_loc = MagicMock()
        form_loc.first = MagicMock()
        form_loc.first.is_visible.return_value = form_visible

        ui_loc = MagicMock()
        ui_loc.first = MagicMock()
        ui_loc.first.is_visible.return_value = ui_visible

        combined = MagicMock()
        combined.first = MagicMock()
        ui_loc.or_.return_value = combined
        page.evaluate.return_value = {"status": api_status, "ok": api_ok}

        lp = LoginPage(page)
        return lp, ui_loc, form_loc

    # Case 1: Redirected to /login -> False even before API
    lp, ui_loc, form_loc = _build_page("https://rasayu-stg.corecotechnologies.com/login", False, True, 200, True)
    assert lp.is_main_app_authenticated(timeout_ms=100) is False

    # Case 2: URL looks like /patients, UI shell mounted, but /api/v1/auth/me returned 401 -> False
    page = MagicMock()
    page.url = "https://rasayu-stg.corecotechnologies.com/patients"
    page.evaluate.return_value = {"status": 401, "ok": False}
    lp = LoginPage(page)
    monkeypatch_ui = MagicMock()
    monkeypatch_ui.first.is_visible.return_value = True
    monkeypatch_form = MagicMock()
    monkeypatch_form.first.is_visible.return_value = False
    monkeypatch_ui.or_.return_value = MagicMock()
    lp.__dict__["protected_ui_marker_override"] = None
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(LoginPage, "protected_ui_marker", property(lambda self: monkeypatch_ui))
        mp.setattr(LoginPage, "unauthenticated_form_marker", property(lambda self: monkeypatch_form))
        assert lp.is_main_app_authenticated(timeout_ms=100) is False

        # Case 3: Both protected UI AND /api/v1/auth/me 200 {user} succeed -> True
        page.evaluate.return_value = {"status": 200, "ok": True}
        assert lp.is_main_app_authenticated(timeout_ms=100) is True


def test_base_page_safe_fill_masks_password_logs(monkeypatch):
    monkeypatch.setattr("shared_tools.base.base_page.expect", MagicMock())
    page = MagicMock()
    loc = MagicMock()
    loc.first = MagicMock()
    page.locator.return_value = loc
    bp = BasePage(page, context_name="TestBase")
    bp.logger = MagicMock()

    bp.safe_fill("#id_password", "SecretPass123", "Password Field", mask_value=True)
    logged_msg = bp.logger.info.call_args[0][0]
    assert "SecretPass123" not in logged_msg
    assert "***REDACTED***" in logged_msg


def test_resolve_headless_mode_precedence():
    cfg_headed = MagicMock()
    cfg_headed.getoption.side_effect = lambda name: name == "--headed"
    assert root_conftest._resolve_headless_mode(cfg_headed) is False

    cfg_headless = MagicMock()
    cfg_headless.getoption.side_effect = lambda name: name == "--headless"
    assert root_conftest._resolve_headless_mode(cfg_headless) is True

    # Compatible with both string option (vanilla pytest) and list option (pytest-playwright action="append")
    cfg_list = MagicMock()
    cfg_list.getoption.return_value = ["chromium"]
    assert root_conftest._resolve_browser_name(cfg_list) == "chromium"

    cfg_empty_list = MagicMock()
    cfg_empty_list.getoption.return_value = []
    assert root_conftest._resolve_browser_name(cfg_empty_list) == "chromium"

    cfg_str = MagicMock()
    cfg_str.getoption.return_value = "chromium"
    assert root_conftest._resolve_browser_name(cfg_str) == "chromium"

    cfg_bad = MagicMock()
    cfg_bad.getoption.return_value = ["firefox"]
    with pytest.raises(pytest.UsageError):
        root_conftest._resolve_browser_name(cfg_bad)


def test_reporter_plugin_redacts_sensitive_parameters(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "SecretPass123")
    plugin = PytestReporterPlugin()
    item = MagicMock()
    item.name = "test_sample"
    item.get_closest_marker.return_value = None
    item.iter_markers.return_value = []
    item.obj = SimpleNamespace(__doc__="Sample")
    item.callspec = SimpleNamespace(params={"payload": {"Username": "ADMIN", "Password": "SecretPass123"}})

    # Simulate Attempt 1 failing (rerun) followed by Attempt 2 passing
    rerun_report = SimpleNamespace(
        nodeid="sample.py::test_sample",
        when="call",
        rerun=0,
        failed=False,
        passed=False,
        skipped=False,
        outcome="rerun",
        longrepr="AssertionError: transient on https://app.test/login?sso_code=secretcode",
        sections=[("stderr", "pw=SecretPass123")],
        duration=0.4,
    )
    plugin.record_test(item, rerun_report, status="RERUN", attempt=1)

    pass_report = SimpleNamespace(
        nodeid="sample.py::test_sample",
        when="call",
        rerun=1,
        failed=False,
        passed=True,
        skipped=False,
        outcome="passed",
        longrepr=None,
        sections=[("stderr", "pw=SecretPass123")],
        duration=0.2,
    )
    plugin.record_test(item, pass_report, status="PASS", attempt=2)

    assert len(plugin.reporter.results) == 1
    rec = plugin.reporter.results[-1]
    assert rec.status == "PASS"
    assert rec.attempt == 2
    assert len(rec.retry_history) == 2
    assert rec.retry_history[0]["status"] == "RERUN"
    assert rec.retry_history[1]["status"] == "PASS"
    assert "FLAKY PASS" in rec.remarks
    assert rec.parameters["Password"] == "***REDACTED***"
    assert "SecretPass123" not in rec.stdout
    assert "secretcode" not in rec.stdout
    assert "secretcode" not in rec.remarks

    telemetry = plugin.build_flakeguard_telemetry()
    assert telemetry["total_tests"] == 1
    assert telemetry["flaky_tests"] == 1
    assert telemetry["tests"][0]["total_attempts"] == 2
    assert telemetry["tests"][0]["attempts"][0]["status"] == "RERUN"
    assert "secretcode" not in telemetry["tests"][0]["attempts"][0]["stacktrace"]


def test_excel_workbooks_discoverable():
    assert DATA_EXCEL_PATH.exists(), f"Missing {DATA_EXCEL_PATH}"
    assert CASES_EXCEL_PATH.exists(), f"Missing {CASES_EXCEL_PATH}"
    assert len(get_all_sheet_names("Rasayu_Test_Data")) >= 10
    assert len(get_all_sheet_names("Rasayu_Test_Cases")) >= 10
