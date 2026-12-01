"""The 22 Pygame tasks of Bug GDB-YYFY have reference solutions that pass their tests.

Each task shipped its starting code (`game/main.py`) as `solution/main.py`, so the
reference solution failed the task's own tests and `mock:solution` could not pass it.
A task must measure something: its tests fail on the starting code and pass on the
reference solution (DESIGN.md § Task Validation Rules). The tests run the way the runner
scores a model: the task's `tests/` beside a `game/` folder holding the code under test.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

TASKS = [
    "bug-fix/space-invaders-002",
    "bug-fix/space-invaders-003",
    "bug-fix/space-invaders-004",
    "feature/breakout-feature-001",
    "feature/breakout-feature-002",
    "feature/breakout-feature-003",
    "feature/breakout-feature-004",
    "feature/breakout-feature-005",
    "feature/breakout-feature-006",
    "feature/breakout-feature-007",
    "feature/snake-feature-003",
    "feature/snake-feature-004",
    "feature/snake-feature-005",
    "feature/space-invaders-feature-001",
    "feature/space-invaders-feature-002",
    "feature/space-invaders-feature-003",
    "feature/space-invaders-feature-004",
    "mini-game/breakout-mini-001",
    "mini-game/snake-mini-001",
    "mini-game/space-invaders-mini-001",
    "optimization/snake-optimization-001",
    "optimization/space-invaders-optimization-001",
]


def run_task_tests(task: str, code: str, tmp_path: Path) -> subprocess.CompletedProcess:
    """Run a task's tests against `game/` or `solution/` in a scratch copy."""
    task_dir = REPO_ROOT / "tasks" / "pygame" / task
    work = tmp_path / "work"
    shutil.copytree(task_dir / code, work / "game", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(task_dir / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    env.pop("TEST_GAME_DIR", None)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
    )


def test_the_list_is_the_bugs_22_tasks():
    assert len(TASKS) == len(set(TASKS)) == 22
    for task in TASKS:
        assert (REPO_ROOT / "tasks" / "pygame" / task / "task.json").is_file(), task


@pytest.mark.parametrize("task", TASKS)
def test_solution_is_not_the_starting_code(task):
    task_dir = REPO_ROOT / "tasks" / "pygame" / task
    assert (task_dir / "game" / "main.py").read_text() != (task_dir / "solution" / "main.py").read_text()


@pytest.mark.parametrize("task", TASKS)
def test_task_tests_fail_on_starting_code(task, tmp_path):
    result = run_task_tests(task, "game", tmp_path)
    # Exit 1 is "tests ran and some failed"; a collection or usage error is not a measurement.
    assert result.returncode == 1, result.stdout[-3000:] + result.stderr[-2000:]


@pytest.mark.parametrize("task", TASKS)
def test_task_tests_pass_on_reference_solution(task, tmp_path):
    result = run_task_tests(task, "solution", tmp_path)
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-2000:]
