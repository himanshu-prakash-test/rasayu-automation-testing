"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: UPDATE Positive Suite (6 Tests).
Validates TC-AYU-UPD-POS-01..02, TC-CC-UPD-POS-01..02, TC-QUES-UPD-POS-01..02.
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
@pytest.mark.positive
class TestRacAyuCcQuesUpdPos:
    """Positive Update suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-UPD-POS-01")
    def test_tc_ayu_upd_pos_01_update_line_of_treatment(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-AYU-UPD-POS-01: Update Line of Treatment Name & Description Preserving ID."""
        acq_update_page.update_line_of_treatment("TC-AYU-UPD-POS-01")

    @pytest.mark.tc_id("TC-AYU-UPD-POS-02")
    def test_tc_ayu_upd_pos_02_deactivate_ayurvedic_downstream(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-AYU-UPD-POS-02: Deactivate Line of Treatment & Check Downstream Availability."""
        acq_update_page.deactivate_ayurvedic_and_verify_downstream("TC-AYU-UPD-POS-02")

    @pytest.mark.tc_id("TC-CC-UPD-POS-01")
    def test_tc_cc_upd_pos_01_update_case_closure_details(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-CC-UPD-POS-01: Update Case Closure Record Name & Description Preserving ID."""
        acq_update_page.update_case_closure_details("TC-CC-UPD-POS-01")

    @pytest.mark.tc_id("TC-CC-UPD-POS-02")
    def test_tc_cc_upd_pos_02_deactivate_case_closure_downstream(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-CC-UPD-POS-02: Deactivate Case Closure Record & Check Closure Workflow."""
        acq_update_page.deactivate_case_closure_and_verify_downstream("TC-CC-UPD-POS-02")

    @pytest.mark.tc_id("TC-QUES-UPD-POS-01")
    def test_tc_ques_upd_pos_01_update_code_mapping_template(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-QUES-UPD-POS-01: Update Questionnaire Code, Disease Mapping & Configuration Template."""
        acq_update_page.update_questionnaire_code_mapping_template("TC-QUES-UPD-POS-01")

    @pytest.mark.tc_id("TC-QUES-UPD-POS-02")
    def test_tc_ques_upd_pos_02_deactivate_questionnaire_downstream(self, acq_update_page: RacAyuCcQuesUpdatePage):
        """TC-QUES-UPD-POS-02: Deactivate Questionnaire Code & Check Downstream Dropdowns."""
        acq_update_page.deactivate_questionnaire_and_verify_downstream("TC-QUES-UPD-POS-02")
