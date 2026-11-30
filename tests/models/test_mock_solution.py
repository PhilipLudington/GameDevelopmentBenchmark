"""Tests for mock:solution answering Pygame, Quake and Julius tasks."""

import json
import shutil
from pathlib import Path

import pytest

from evaluation.c_parser import parse_c_code_blocks
from evaluation.runner import EvaluationRunner
from models.base import ModelError, create_model

REPO = Path(__file__).resolve().parents[2]
PONG_002 = REPO / "tasks/pygame/bug-fix/pong-002"
QUAKE_001 = REPO / "tasks/quake/bug-fix/quake-001"
QUAKE_002 = REPO / "tasks/quake/bug-fix/quake-002"
JULIUS_SYNTHETIC = REPO / "tasks/julius/crash-fix/julius-023"
JULIUS_HISTORICAL = REPO / "tasks/julius/game-logic/julius-005"


def _answer(task_dir: Path) -> str:
    model = create_model("mock:solution")
    return model.generate("prompt", {"task_dir": str(task_dir)}).content


def _parse_python(reply: str) -> dict[str, str]:
    runner = EvaluationRunner(PONG_002, create_model("mock:pass"))
    return runner.parse_code_blocks(reply)


def _make_task(tmp_path: Path, engine: str) -> Path:
    task = tmp_path / "task"
    task.mkdir()
    (task / "task.json").write_text(json.dumps({"engine": engine}))
    return task


class TestPygameReply:
    def test_runner_parser_reads_back_the_solution_file(self):
        """The reply parses to exactly solution/main.py, as the runner applies it."""
        changes = _parse_python(_answer(PONG_002))
        expected = (PONG_002 / "solution/main.py").read_text().strip()
        assert changes == {"main.py": expected}

    def test_subfolders_of_solution_are_skipped(self, tmp_path):
        task = _make_task(tmp_path, "pygame")
        (task / "solution/__pycache__").mkdir(parents=True)
        (task / "solution/main.py").write_text("x = 1\n")
        (task / "solution/__pycache__/stale.py").write_text("y = 2\n")
        changes = _parse_python(_answer(task))
        assert changes == {"main.py": "x = 1"}


class TestQuakeReply:
    def test_c_parser_reads_back_every_solution_file(self):
        """Each .c and .h file of solution/ comes back under its own name."""
        changes = parse_c_code_blocks(_answer(QUAKE_002))
        solution = QUAKE_002 / "solution"
        expected = {
            p.name: p.read_text().strip()
            for p in solution.iterdir()
            if p.suffix in (".c", ".h")
        }
        assert set(expected) == {"quakedef.h", "zone.c"}
        assert changes == expected


class TestMissingSolution:
    @pytest.mark.parametrize("engine", ["pygame", "quake"])
    def test_no_solution_folder_raises_naming_it(self, tmp_path, engine):
        task = _make_task(tmp_path, engine)
        with pytest.raises(ModelError, match=str(task / "solution")):
            _answer(task)

    @pytest.mark.parametrize(
        "engine,stray", [("pygame", "notes.txt"), ("quake", "notes.py")]
    )
    def test_no_source_file_raises(self, tmp_path, engine, stray):
        task = _make_task(tmp_path, engine)
        (task / "solution").mkdir()
        (task / "solution" / stray).write_text("not a source file\n")
        with pytest.raises(ModelError, match="Solution source files not found"):
            _answer(task)


class TestJuliusUnchanged:
    def test_synthetic_task_answers_with_fix_patch(self):
        patch = (JULIUS_SYNTHETIC / "solution/fix.patch").read_text()
        assert _answer(JULIUS_SYNTHETIC) == f"```diff\n{patch}\n```"

    def test_historical_task_answers_with_reversed_buggy_patch(self):
        patch = (JULIUS_HISTORICAL / "buggy.patch").read_text()
        assert _answer(JULIUS_HISTORICAL) == f"```diff\nREVERSE:{patch}\n```"


class TestRunnerPassesTaskDir:
    def test_pygame_task_passes_end_to_end(self):
        """The Pygame runner hands mock:solution the task folder, and the rebuilt task passes."""
        result = EvaluationRunner(PONG_002, create_model("mock:solution")).run()
        assert result.error is None
        assert result.success, result.test_results

    @pytest.mark.skipif(shutil.which("gcc") is None, reason="needs a C compiler")
    def test_quake_task_passes_end_to_end(self):
        """The Quake runner hands mock:solution the task folder, and the task passes."""
        result = EvaluationRunner(QUAKE_001, create_model("mock:solution")).run()
        assert result.error is None
        assert result.success, result.test_results
