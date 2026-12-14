import logging
import sys
from datetime import datetime

try:
    from shared_tools.utils.env_config import redact_sensitive_text
except ImportError:
    from utils.env_config import redact_sensitive_text


class _SecretRedactionFilter(logging.Filter):
    """Automatically scrubs credentials, SSO codes, cookies, and tokens from emitted log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            rendered = record.getMessage()
            scrubbed = redact_sensitive_text(rendered)
            if scrubbed != rendered:
                record.msg = scrubbed
                record.args = ()
        except Exception:
            pass
        return True


class CustomLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        if not self.logger.handlers:
            self.logger.setLevel(logging.INFO)
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                fmt="[%(levelname)s] [%(asctime)s] [%(name)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            handler.setFormatter(formatter)
            handler.addFilter(_SecretRedactionFilter())
            self.logger.addHandler(handler)

    def info(self, msg: str, *args):
        self.logger.info(msg, *args)

    def debug(self, msg: str, *args):
        self.logger.debug(msg, *args)

    def warn(self, msg: str, *args):
        self.logger.warning(msg, *args)

    def warning(self, msg: str, *args):
        self.logger.warning(msg, *args)

    def error(self, msg: str, *args):
        self.logger.error(msg, *args)

    def step(self, step_num: int, description: str):
        self.logger.info(f"--- [STEP {step_num}] {description} ---")


def get_logger(name: str) -> CustomLogger:
    return CustomLogger(name)
