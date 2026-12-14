"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: DELETE Negative Suite (3 Tests).
Validates TC-AYU-DEL-NEG-01, TC-CC-DEL-NEG-01, TC-QUES-DEL-NEG-01.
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

from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_delete_page import RacAyuCcQuesDeletePage  # noqa: E402
from rac_ayu_cc_ques_pkg.tests.acq_fixtures import acq_delete_page  # noqa: E402, F401


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.ayu_cc_ques
@pytest.mark.delete
@pytest.mark.negative
class TestRacAyuCcQuesDelNeg:
    """Negative Delete suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-DEL-NEG-01")
    def test_tc_ayu_del_neg_01_cancel_ayurvedic_deletion(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-AYU-DEL-NEG-01: Cancel Delete Confirmation on Line of Treatment and Retain."""
        acq_delete_page.verify_cancel_ayurvedic_deletion("TC-AYU-DEL-NEG-01")

    @pytest.mark.tc_id("TC-CC-DEL-NEG-01")
    def test_tc_cc_del_neg_01_cancel_case_closure_deletion(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-CC-DEL-NEG-01: Cancel Delete Confirmation on Case Closure Record and Retain."""
        acq_delete_page.verify_cancel_case_closure_deletion("TC-CC-DEL-NEG-01")

    @pytest.mark.tc_id("TC-QUES-DEL-NEG-01")
    def test_tc_ques_del_neg_01_cancel_questionnaire_deletion(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-QUES-DEL-NEG-01: Cancel Delete Confirmation on Questionnaire Code and Retain."""
        acq_delete_page.verify_cancel_questionnaire_deletion("TC-QUES-DEL-NEG-01")
