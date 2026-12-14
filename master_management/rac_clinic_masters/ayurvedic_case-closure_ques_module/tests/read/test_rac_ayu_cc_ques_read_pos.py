"""
RAC Clinic Masters - Ayurvedic, Case Closure & Questionnaires: READ Positive Suite (6 Tests).
Validates TC-AYU-READ-POS-01..02, TC-CC-READ-POS-01..02, TC-QUES-READ-POS-01..02.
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
@pytest.mark.positive
class TestRacAyuCcQuesReadPos:
    """Positive Read suite for RAC Ayurvedic, Case Closure & Questionnaires Masters (6 Test Cases)."""

    @pytest.mark.tc_id("TC-AYU-READ-POS-01")
    def test_tc_ayu_read_pos_01_controls_dash_and_isolation(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-AYU-READ-POS-01: Verify Line of Treatment Grid, Empty Dash, History & RAC<->DWC Isolation."""
        acq_read_page.verify_ayurvedic_controls_dash_and_isolation("TC-AYU-READ-POS-01")

    @pytest.mark.tc_id("TC-AYU-READ-POS-02")
    def test_tc_ayu_read_pos_02_search_variants(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-AYU-READ-POS-02: Verify Exact, Partial & Mixed-Case Search in Line of Treatment."""
        acq_read_page.verify_ayurvedic_search_variants("TC-AYU-READ-POS-02")

    @pytest.mark.tc_id("TC-CC-READ-POS-01")
    def test_tc_cc_read_pos_01_controls_and_isolation(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-CC-READ-POS-01: Inspect All 6 Case Closure Masters, Routing, History & RAC<->DWC Isolation."""
        acq_read_page.verify_case_closure_controls_and_isolation("TC-CC-READ-POS-01")

    @pytest.mark.tc_id("TC-CC-READ-POS-02")
    def test_tc_cc_read_pos_02_search_variants(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-CC-READ-POS-02: Verify Exact, Partial & Mixed-Case Search Across Case Closure Masters."""
        acq_read_page.verify_case_closure_search_variants("TC-CC-READ-POS-02")

    @pytest.mark.tc_id("TC-QUES-READ-POS-01")
    def test_tc_ques_read_pos_01_controls_and_isolation(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-QUES-READ-POS-01: Inspect All 3 Questionnaire Masters, Pagination & RAC<->DWC Isolation."""
        acq_read_page.verify_questionnaires_controls_and_isolation("TC-QUES-READ-POS-01")

    @pytest.mark.tc_id("TC-QUES-READ-POS-02")
    def test_tc_ques_read_pos_02_search_variants(self, acq_read_page: RacAyuCcQuesReadPage):
        """TC-QUES-READ-POS-02: Verify Exact, Partial & Mixed-Case Search Across Questionnaires."""
        acq_read_page.verify_questionnaires_search_variants("TC-QUES-READ-POS-02")
