"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: UPDATE Negative Suite (6 Tests).
Validates TC-AYU-UPD-NEG-01..02, TC-CC-UPD-NEG-01..02, TC-QUES-UPD-NEG-01..02.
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

from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_update_page import RacAyuCcQuesUpdatePage  # noqa: E402
from rac_ayu_cc_ques_pkg.tests.acq_fixtures import acq_update_page  # noqa: E402, F401


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.ayu_cc_ques
@pytest.mark.update
@pytest.mark.negative
class TestRacAyuCcQuesUpdNeg:
    """Negative Update suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-UPD-NEG-01")
    def test_tc_ayu_upd_neg_01_duplicate_and_blank_update(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-AYU-UPD-NEG-01: Reject Duplicate or Blank Line of Treatment Update."""
        acq_update_page.attempt_ayurvedic_duplicate_and_blank_update("TC-AYU-UPD-NEG-01")

    @pytest.mark.tc_id("TC-AYU-UPD-NEG-02")
    def test_tc_ayu_upd_neg_02_cancel_esc_discard(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-AYU-UPD-NEG-02: Discard Unsaved Line of Treatment Edits via Cancel / Esc."""
        acq_update_page.attempt_ayurvedic_cancel_esc_discard("TC-AYU-UPD-NEG-02")

    @pytest.mark.tc_id("TC-CC-UPD-NEG-01")
    def test_tc_cc_upd_neg_01_duplicate_and_blank_update(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-CC-UPD-NEG-01: Reject Duplicate or Blank Case Closure Record Update."""
        acq_update_page.attempt_case_closure_duplicate_and_blank_update("TC-CC-UPD-NEG-01")

    @pytest.mark.tc_id("TC-CC-UPD-NEG-02")
    def test_tc_cc_upd_neg_02_cancel_esc_discard(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-CC-UPD-NEG-02: Discard Unsaved Case Closure Edits via Cancel / Esc."""
        acq_update_page.attempt_case_closure_cancel_esc_discard("TC-CC-UPD-NEG-02")

    @pytest.mark.tc_id("TC-QUES-UPD-NEG-01")
    def test_tc_ques_upd_neg_01_duplicate_and_blank_update(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-QUES-UPD-NEG-01: Reject Duplicate or Blank Questionnaire Code Update."""
        acq_update_page.attempt_questionnaire_duplicate_and_blank_update("TC-QUES-UPD-NEG-01")

    @pytest.mark.tc_id("TC-QUES-UPD-NEG-02")
    def test_tc_ques_upd_neg_02_cancel_esc_discard(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-QUES-UPD-NEG-02: Discard Unsaved Configuration Template Edits via Cancel / Esc."""
        acq_update_page.attempt_questionnaire_cancel_esc_discard("TC-QUES-UPD-NEG-02")
