"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: READ Negative Suite (3 Tests).
Validates TC-AYU-READ-NEG-01, TC-CC-READ-NEG-01, TC-QUES-READ-NEG-01.
Strictly 100% Zero Hardcoding: dynamically loads inputs from 'CRUDrac_ayu_cc_ques'.
"""
import sys
import types
from pathlib import Path
import pytest

_MOD_DIR = Path(__file__).resolve().parents[2]
if "rac_ayu_cc_ques_pkg" not in sys.modules:
    _pkg = types.ModuleType("rac_ayu_cc_ques_pkg")
    _pkg.__path__ = [str(_MOD_DIR)]
    _pkg.__package__ = "rac_ayu_cc_ques_pkg"
    sys.modules["rac_ayu_cc_ques_pkg"] = _pkg

from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_read_page import RacAyuCcQuesReadPage  # noqa: E402
from rac_ayu_cc_ques_pkg.tests.acq_fixtures import acq_read_page  # noqa: E402, F401


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.ayu_cc_ques
@pytest.mark.read
@pytest.mark.negative
class TestRacAyuCcQuesReadNeg:
    """Negative Read suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-READ-NEG-01")
    def test_tc_ayu_read_neg_01_nonexistent_special_reset(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-AYU-READ-NEG-01: Non-Existent & Special Char Search + Clear Reset in Line of Treatment."""
        acq_read_page.verify_ayurvedic_nonexistent_and_reset("TC-AYU-READ-NEG-01")

    @pytest.mark.tc_id("TC-CC-READ-NEG-01")
    def test_tc_cc_read_neg_01_nonexistent_special_reset(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-CC-READ-NEG-01: Non-Existent & Special Char Search + Clear Reset in Case Closure."""
        acq_read_page.verify_case_closure_nonexistent_and_reset("TC-CC-READ-NEG-01")

    @pytest.mark.tc_id("TC-QUES-READ-NEG-01")
    def test_tc_ques_read_neg_01_nonexistent_special_reset(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-QUES-READ-NEG-01: Non-Existent & Special Char Search + Clear Reset in Questionnaires."""
        acq_read_page.verify_questionnaires_nonexistent_and_reset("TC-QUES-READ-NEG-01")
