import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from dotenv import load_dotenv


# Dynamically locate project root
def _find_project_root() -> Path:
    curr = Path(__file__).resolve().parent
    while curr.parent != curr:
        if (curr / "pytest.ini").exists() or (curr / ".env").exists():
            return curr
        curr = curr.parent
    return Path(__file__).resolve().parent.parent


ROOT_DIR = _find_project_root()
load_dotenv(ROOT_DIR / ".env")


SENSITIVE_KEY_TERMS = (
    "password",
    "passwd",
    "pwd",
    "secret",
    "token",
    "sso_code",
    "authorization",
    "cookie",
    "session",
)


def _env_bool(name: str, default: bool = False) -> bool:
    """Parses a boolean environment variable safely."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in ("true", "1", "yes", "on")


def is_sensitive_key(key_or_label: Optional[str]) -> bool:
    """Returns True if a field name or description likely holds secrets or tokens."""
    if not key_or_label:
        return False
    lowered = str(key_or_label).lower()
    return any(term in lowered for term in SENSITIVE_KEY_TERMS)


def sanitize_url_for_log(url: str) -> str:
    """Redacts sensitive query parameters (e.g. sso_code, token) from URLs before logging."""
    if not url:
        return url
    try:
        parts = urlsplit(url)
        if not parts.query:
            return url
        sanitized_qs = []
        for k, v in parse_qsl(parts.query, keep_blank_values=True):
            if is_sensitive_key(k) or k.lower() == "code":
                sanitized_qs.append((k, "REDACTED"))
            else:
                sanitized_qs.append((k, v))
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(sanitized_qs), parts.fragment))
    except Exception:
        return re.sub(r"([?&](?:sso_code|code|token|access_token|password|secret)=)[^&#\s]+", r"\1REDACTED", url, flags=re.I)


def redact_sensitive_text(text: str) -> str:
    """Scrubs configured passwords, bearer tokens, cookies, and sensitive query parameters from diagnostic strings."""
    if not text:
        return text
    cleaned = re.sub(
        r"([?&](?:sso_code|code|token|access_token|refresh_token|password|secret)=)[^&#\s'\"]+",
        r"\1REDACTED",
        text,
        flags=re.I,
    )
    cleaned = re.sub(
        r"""(['"]?(?:sso_code|access_token|refresh_token|accessToken|token|password|secret)['"]?\s*[:=]\s*['"]?)(?!\*{0,3}REDACTED)[^'"\s,}]+""",
        r"\1REDACTED",
        cleaned,
        flags=re.I,
    )
    cleaned = re.sub(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", r"\1REDACTED", cleaned, flags=re.I)
    cleaned = re.sub(r"((?:csrftoken|sessionid)=)[^;\s'\"]+", r"\1REDACTED", cleaned, flags=re.I)
    admin_pwd = os.getenv("ADMIN_PASSWORD", "")
    if admin_pwd and len(admin_pwd) >= 3:
        cleaned = cleaned.replace(admin_pwd, "***REDACTED***")
    return cleaned


@dataclass(frozen=True)
class EnvironmentConfig:
    """Universal environment configuration loaded from .env."""
    base_url: str
    admin_username: str
    admin_password: str
    default_clinic: str
    is_headless: bool
    browser_timeout: int
    viewport_width: int
    viewport_height: int
    auto_open_report: bool
    main_app_url: str
    default_patient_id: str
    default_patient_name: str
    ignore_https_errors: bool = False
    chromium_no_sandbox: bool = False
    chromium_disable_dev_shm_usage: bool = False


def load_env() -> EnvironmentConfig:
    base_url = os.getenv("BASE_URL", "http://54.169.232.62/admin/")
    admin_username = os.getenv("ADMIN_USERNAME", "")
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    default_clinic = os.getenv("DEFAULT_CLINIC", "RAC")
    is_headless = os.getenv("HEADLESS", "true").lower() != "false"
    browser_timeout = int(os.getenv("BROWSER_TIMEOUT", "30000"))
    viewport_width = int(os.getenv("VIEWPORT_WIDTH", "1920"))
    viewport_height = int(os.getenv("VIEWPORT_HEIGHT", "1080"))
    auto_open_report = _env_bool("AUTO_OPEN_REPORT", default=False)
    main_app_url = os.getenv("MAIN_APP_URL", "https://rasayu-stg.corecotechnologies.com/").rstrip("/")
    default_patient_id = os.getenv("DEFAULT_PATIENT_ID", "")
    default_patient_name = os.getenv("DEFAULT_PATIENT_NAME", "")
    ignore_https_errors = _env_bool("IGNORE_HTTPS_ERRORS", default=False)
    chromium_no_sandbox = _env_bool("CHROMIUM_NO_SANDBOX", default=False)
    chromium_disable_dev_shm_usage = _env_bool("CHROMIUM_DISABLE_DEV_SHM_USAGE", default=False)

    if not admin_username or not admin_password:
        raise ValueError(
            "Missing ADMIN_USERNAME or ADMIN_PASSWORD in environment! "
            "Please ensure your .env file is configured."
        )

    return EnvironmentConfig(
        base_url=base_url,
        admin_username=admin_username,
        admin_password=admin_password,
        default_clinic=default_clinic,
        is_headless=is_headless,
        browser_timeout=browser_timeout,
        viewport_width=viewport_width,
        viewport_height=viewport_height,
        auto_open_report=auto_open_report,
        main_app_url=main_app_url,
        default_patient_id=default_patient_id,
        default_patient_name=default_patient_name,
        ignore_https_errors=ignore_https_errors,
        chromium_no_sandbox=chromium_no_sandbox,
        chromium_disable_dev_shm_usage=chromium_disable_dev_shm_usage,
    )


# Global singleton instance
config = load_env()
