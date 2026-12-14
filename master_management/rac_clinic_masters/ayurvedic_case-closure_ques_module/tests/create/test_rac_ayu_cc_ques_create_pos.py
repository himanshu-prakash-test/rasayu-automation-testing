"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: CREATE Positive Suite (6 Tests).
Validates TC-AYU-CREATE-POS-01, TC-CC-CREATE-POS-01..02, TC-QUES-CREATE-POS-01..03.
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
@pytest.mark.positive
class TestRacAyuCcQuesCreatePos:
    """Positive Create suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-CREATE-POS-01")
    def test_tc_ayu_create_pos_01_line_of_treatment(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-AYU-CREATE-POS-01: Create Valid Active Line of Treatment Record."""
        acq_create_page.create_line_of_treatment("TC-AYU-CREATE-POS-01")

    @pytest.mark.tc_id("TC-CC-CREATE-POS-01")
    def test_tc_cc_create_pos_01_standalone_case_closure_masters(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-CC-CREATE-POS-01: Create Valid Records Across Standalone Case Closure Sub-Masters."""
        acq_create_page.create_standalone_case_closure_submasters("TC-CC-CREATE-POS-01")

    @pytest.mark.tc_id("TC-CC-CREATE-POS-02")
    def test_tc_cc_create_pos_02_referral_subtype(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-CC-CREATE-POS-02: Create Valid Referral Subtype Master Record."""
        acq_create_page.create_referral_subtype("TC-CC-CREATE-POS-02")

    @pytest.mark.tc_id("TC-QUES-CREATE-POS-01")
    def test_tc_ques_create_pos_01_questionnaire_code(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-QUES-CREATE-POS-01: Create Questionnaire Code & Verify Selectable Downstream."""
        acq_create_page.create_questionnaire_code("TC-QUES-CREATE-POS-01")

    @pytest.mark.tc_id("TC-QUES-CREATE-POS-02")
    def test_tc_ques_create_pos_02_questionnaire_disease_mapping(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-QUES-CREATE-POS-02: Create Questionnaire Disease & Symptom Mapping."""
        acq_create_page.create_questionnaire_disease_mapping("TC-QUES-CREATE-POS-02")

    @pytest.mark.tc_id("TC-QUES-CREATE-POS-03")
    def test_tc_ques_create_pos_03_configuration_template(self, acq_create_page: RacAyuCcQuesCreatePage):
        """TC-QUES-CREATE-POS-03: Create & Publish Questionnaire Configuration Template."""
        acq_create_page.create_questionnaire_config_template("TC-QUES-CREATE-POS-03")
