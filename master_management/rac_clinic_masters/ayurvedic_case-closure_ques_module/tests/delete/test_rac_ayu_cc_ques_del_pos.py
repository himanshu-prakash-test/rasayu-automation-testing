"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: DELETE Positive Suite (3 Tests).
Validates TC-AYU-DEL-POS-01, TC-CC-DEL-POS-01, TC-QUES-DEL-POS-01.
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
@pytest.mark.positive
class TestRacAyuCcQuesDelPos:
    """Positive Delete suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (3 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-DEL-POS-01")
    def test_tc_ayu_del_pos_01_delete_unlinked_ayurvedic(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-AYU-DEL-POS-01: Delete Unlinked Line of Treatment Record and Confirm Removal."""
        acq_delete_page.delete_unlinked_ayurvedic_record("TC-AYU-DEL-POS-01")

    @pytest.mark.tc_id("TC-CC-DEL-POS-01")
    def test_tc_cc_del_pos_01_delete_unlinked_case_closure(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-CC-DEL-POS-01: Delete Unlinked Case Closure Record and Confirm Removal."""
        acq_delete_page.delete_unlinked_case_closure_record("TC-CC-DEL-POS-01")

    @pytest.mark.tc_id("TC-QUES-DEL-POS-01")
    def test_tc_ques_del_pos_01_delete_unlinked_questionnaire_and_mapping(self, acq_delete_page: RacAyuCcQuesDeletePage):
        """TC-QUES-DEL-POS-01: Delete Mapping Row and Unlinked Questionnaire Code."""
        acq_delete_page.delete_unlinked_questionnaire_and_mapping("TC-QUES-DEL-POS-01")
