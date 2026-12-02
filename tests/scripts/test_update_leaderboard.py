"""Tests for scripts/update_leaderboard.py's Task Changes note.

DESIGN.md § Task Validation Rules: a rebuilt task keeps its id, its old scores stand,
and LEADERBOARD.md notes the tasks that changed and the date.
"""

from pathlib import Path

from scripts.update_leaderboard import generate_markdown, task_changes_markdown

REPO_ROOT = Path(__file__).resolve().parents[2]

EMPTY_LEADERBOARD = {"generated_at": "2026-11-29T00:00:00Z", "leaderboard": []}


def test_generated_leaderboard_notes_the_pong_rebuild():
    markdown = generate_markdown(EMPTY_LEADERBOARD)
    assert "## Task Changes" in markdown
    assert "**2026-11-29:** `pong-002` to `pong-010` were rebuilt" in markdown


def test_generated_leaderboard_notes_the_three_fixed_pygame_tests():
    markdown = generate_markdown(EMPTY_LEADERBOARD)
    assert (
        "**2026-12-01:** `snake-optimization-001`, `space-invaders-003` and "
        "`space-invaders-feature-001` have fixed tests"
    ) in markdown


def test_task_changes_come_before_how_to_run():
    markdown = generate_markdown(EMPTY_LEADERBOARD)
    assert markdown.index("## Task Changes") < markdown.index("## How to Run")


def test_committed_leaderboard_carries_the_generated_note():
    section = "\n".join(task_changes_markdown())
    assert section in (REPO_ROOT / "LEADERBOARD.md").read_text()
