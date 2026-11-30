"""Tests for scoring C (Quake) tasks whose evaluation lists "performance" (Bug GDB-Q8SG)."""

from pathlib import Path

import pytest

import evaluation.runner as runner_module
from evaluation.c_test_runner import CTestResult
from evaluation.runner import EvaluationRunner
from models.base import create_model

REPO = Path(__file__).resolve().parents[2]
QUAKE_OPT_001 = REPO / "tasks/quake/optimization/quake-opt-001"
QUAKE_FEAT_002 = REPO / "tasks/quake/feature/quake-feat-002"


class MakeOk:
    success = True
    stdout = "timings"
    stderr = ""


class FakeSandbox:
    """Stands in for CSandbox: records every make target asked of it; each succeeds."""

    def __init__(self):
        self.make_targets: list[str] = []

    def run_make(self, target: str = "test", **_kwargs):
        self.make_targets.append(target)
        return MakeOk()


class AllPassRunner:
    """Stands in for CTestRunner: every one of 4 tests passes."""

    def __init__(self, sandbox, timeout=120):
        self.sandbox = sandbox

    def run(self):
        return CTestResult(passed=4, failed=0, errors=0, skipped=0, total=4,
                           success=True, output="all passed")


@pytest.fixture
def all_tests_pass(monkeypatch):
    monkeypatch.setattr(runner_module, "CTestRunner", AllPassRunner)


@pytest.mark.parametrize("task_dir", [QUAKE_OPT_001, QUAKE_FEAT_002])
def test_performance_task_with_every_test_passing_scores_full(task_dir, all_tests_pass):
    """A Quake task listing "performance" scores 1.0 when every test passes."""
    runner = EvaluationRunner(task_dir, create_model("mock:pass"))
    runner.load_task()
    assert "performance" in runner.task_config.evaluation

    results = runner._run_c_evaluation_phases(FakeSandbox())

    assert runner.calculate_score(results) == 1.0


def test_performance_phase_is_recorded_unscored_and_runs_no_make(all_tests_pass):
    """The C performance phase is marked not_implemented and never runs `make compare`."""
    runner = EvaluationRunner(QUAKE_OPT_001, create_model("mock:pass"))
    runner.load_task()
    sandbox = FakeSandbox()

    results = runner._run_c_evaluation_phases(sandbox)

    assert results["performance"] == {"status": "not_implemented"}
    assert sandbox.make_targets == []
