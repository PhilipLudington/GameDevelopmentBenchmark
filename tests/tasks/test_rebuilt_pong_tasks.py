"""The 9 rebuilt Pong tasks measure something (DESIGN.md § Task Validation Rules).

Each task's own tests must fail on its starting code (`game/`) and pass on its
reference solution (`solution/`), the way the runner scores a model: the task's
`tests/` beside a `game/` folder holding the code under test
(`docs/decisions/2026-11-29-rebuild-hollow-pong-tasks.md`).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

REBUILT = [
    "bug-fix/pong-002",
    "bug-fix/pong-003",
    "bug-fix/pong-004",
    "bug-fix/pong-005",
    "feature/pong-006",
    "feature/pong-007",
    "feature/pong-008",
    "optimization/pong-009",
    "mini-game/pong-010",
]


def run_task_tests(task: str, code: str, tmp_path: Path) -> subprocess.CompletedProcess:
    """Run a task's tests against `game/` or `solution/` in a scratch copy."""
    task_dir = REPO_ROOT / "tasks" / "pygame" / task
    work = tmp_path / "work"
    shutil.copytree(task_dir / code, work / "game", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(task_dir / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    return subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
    )


@pytest.mark.parametrize("task", REBUILT)
def test_task_tests_fail_on_starting_code(task, tmp_path):
    result = run_task_tests(task, "game", tmp_path)
    # Exit 1 is "tests ran and some failed"; a collection or usage error is not a measurement.
    assert result.returncode == 1, result.stdout[-3000:] + result.stderr[-2000:]


@pytest.mark.parametrize("task", REBUILT)
def test_task_tests_pass_on_reference_solution(task, tmp_path):
    result = run_task_tests(task, "solution", tmp_path)
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-2000:]


@pytest.mark.parametrize("task", REBUILT)
def test_solution_is_not_the_starting_code(task):
    task_dir = REPO_ROOT / "tasks" / "pygame" / task
    assert (task_dir / "game" / "main.py").read_text() != (task_dir / "solution" / "main.py").read_text()
