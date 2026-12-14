"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: CREATE Negative Suite (6 Tests).
Validates TC-AYU-CREATE-NEG-01..02, TC-CC-CREATE-NEG-01..02, TC-QUES-CREATE-NEG-01..02.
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

from rac_ayu_cc_ques_pkg.pages.rac_ayu_cc_ques_create_page import RacAyuCcQuesCreatePage  # noqa: E402
from rac_ayu_cc_ques_pkg.tests.acq_fixtures import acq_create_page  # noqa: E402, F401


@pytest.mark.master
@pytest.mark.rac
@pytest.mark.ayu_cc_ques
@pytest.mark.create
@pytest.mark.negative
class TestRacAyuCcQuesCreateNeg:
    """Negative Create suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-CREATE-NEG-01")
    def test_tc_ayu_create_neg_01_mandatory_field_validation(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-AYU-CREATE-NEG-01: Block Blank Line of Treatment Record Creation."""
        acq_create_page.attempt_ayurvedic_mandatory_empty("TC-AYU-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-AYU-CREATE-NEG-02")
    def test_tc_ayu_create_neg_02_duplicate_prevention(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-AYU-CREATE-NEG-02: Block Duplicate Line of Treatment (Exact/Case/Whitespace)."""
        acq_create_page.attempt_ayurvedic_duplicate_blocked("TC-AYU-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-CC-CREATE-NEG-01")
    def test_tc_cc_create_neg_01_mandatory_field_validation(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-CC-CREATE-NEG-01: Block Blank Mandatory Fields Across Case Closure Masters."""
        acq_create_page.attempt_case_closure_mandatory_empty("TC-CC-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-CC-CREATE-NEG-02")
    def test_tc_cc_create_neg_02_duplicate_prevention(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-CC-CREATE-NEG-02: Block Duplicate Case Closure Records (Exact/Case/Whitespace)."""
        acq_create_page.attempt_case_closure_duplicate_blocked("TC-CC-CREATE-NEG-02")

    @pytest.mark.tc_id("TC-QUES-CREATE-NEG-01")
    def test_tc_ques_create_neg_01_mandatory_field_validation(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-QUES-CREATE-NEG-01: Block Mandatory Blank Fields Across Questionnaires Sub-Masters."""
        acq_create_page.attempt_questionnaires_mandatory_empty("TC-QUES-CREATE-NEG-01")

    @pytest.mark.tc_id("TC-QUES-CREATE-NEG-02")
    def test_tc_ques_create_neg_02_duplicate_prevention(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-QUES-CREATE-NEG-02: Block Duplicate Questionnaire Code and Mapping Creation."""
        acq_create_page.attempt_questionnaires_duplicate_blocked("TC-QUES-CREATE-NEG-02")
