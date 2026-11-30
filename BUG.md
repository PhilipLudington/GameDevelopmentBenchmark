# Project Bugs

> **Written for Claude.** Precise for a later session, not easy reading. To review it, ask Claude to explain it in plain words and judge the explanation.

## [x] Bug 1: Task validation rejects 99 of the 225 shipped tasks

**Status:** Fixed

**System:** task validation — `scripts/validate_task.py`, `schemas/task_schema.json`, the tasks' `task.json` and `solution/` folders

**Description:** `scripts/validate_task.py` fails 99 shipped tasks, so the Phase 5 test gate ("`pytest tests/` plus task validation") cannot be green. The checks and the tasks disagree in four ways:
- All 50 Julius tasks: no `game/` folder and no `.c`/`.h` file in `solution/`. They ship as patches (`buggy.patch` or `solution/fix.patch`), which `models/cli_model.py` `mock:solution` reads.
- 34 Julius tasks have `"expected_asan_error": null`, where the schema wants a string; 10 have `"commit": "synthetic"`, where the schema wants a hex hash.
- 40 Pygame tasks (Space Invaders, Tower Defense) have an `id` with an underscore, which the schema's `^[a-z0-9-]+$` rejects.
- 9 Pong tasks (`pong-002` to `pong-010`) have an empty `solution/` folder.

Which side is wrong (the validator and schema, or the tasks) is not yet decided per case.

**Steps to reproduce:**
1. `for t in tasks/*/*/*/; do venv/bin/python scripts/validate_task.py "$t" --quiet >/dev/null 2>&1 || echo "$t"; done | wc -l`

**Expected:** 0 (every shipped task validates).

**Actual:** 99 (2026-11-18, at `a490ae5`).

**Verified by:** the steps to reproduce above — answer key: **Expected** (`rules/plan-format.md` § Verified by)

**Found by:** writing `CLAUDE.md` (Phase 5), 2026-11-18, while running its validation loop as written.

**Fix:** The tasks were changed to fit the rules (Philip, 2026-11-22, `DESIGN.md` § Task Validation Rules). `scripts/validate_task.py` reports every schema error, checks that a task's `id` equals its folder name, and checks each engine's layout: Julius needs `buggy.patch` and `solution/fix.patch` and no `game/`, every other engine needs `game/`. `schemas/task_schema.json` adds the Julius categories `crash-fix`, `game-logic` and `visual`, and its `commit` takes a hex hash or exactly `"synthetic"`. The 40 underscore ids and their folders were renamed to hyphens everywhere (tasks, `BASELINE.md`, `run_remaining.sh`, the generators, `results/run-log.json`, the local raw run folders), along with the `space_invaders` tag. The 9 Snake folders whose names differed from their ids were renamed to the ids. `expected_asan_error: null` was deleted from 34 Julius tasks, and the empty local Pong `solution/` folders were removed.

**Test:** `tests/scripts/test_validate_task.py`

---

## [ ] Bug GDB-YYFY: 22 Pygame tasks ship their starting code as the reference solution

**Status:** Open

**System:** Pygame reference solutions — the `solution/main.py` of each task below

**Description:** In 22 Pygame tasks, `solution/main.py` is byte-for-byte the same file as `game/main.py`. Their tests fail on that code (the tasks do measure something), so the reference solution fails its own tests and `mock:solution` cannot pass them. The 22 are `breakout-feature-001` to `-007`, `breakout-mini-001` (all added in d7314cf), and `snake-feature-003` to `-005`, `snake-mini-001`, `snake-optimization-001`, `space-invaders-002` to `-004`, `space-invaders-feature-001` to `-004`, `space-invaders-mini-001`, `space-invaders-optimization-001` (all added in 0b37687). Plain and `--strict` validation pass them, since they only check that `solution/` holds a source file.

**Steps to reproduce:**
1. `for d in tasks/pygame/*/*/; do cmp -s "$d/solution/main.py" "$d/game/main.py" && echo "$d"; done | wc -l`
2. `venv/bin/python scripts/run_benchmark.py -m mock:solution --engine pygame -o <scratch dir> --no-report` (it also appends to `results/run-log.json`; restore that file after: Debt GDB-RSUA)

**Expected:** 0 from step 1, and 165/165 passed from step 2 (`PLAN.md` Phase 1 Testing Strategy: "reference solution passes, broken code fails").

**Actual:** 22 from step 1, and 143/165 from step 2; the 22 failures are exactly step 1's tasks (2026-11-30, branch `teach-mock-solution-pygame-quake`).

**Verified by:** the steps to reproduce above — answer key: **Expected**

**Found by:** the first `mock:solution` sweep over the Pygame tasks, while teaching `mock:solution` to answer Pygame and Quake tasks (Phase 5), 2026-11-30.

---

## [ ] Bug GDB-Q8SG: Quake tasks scored on performance can never score above 0.5

**Status:** Open

**System:** C task scoring — `evaluation/runner.py` `_run_c_evaluation_phases` and `calculate_score`

**Description:** For a Quake task whose `task.json` `evaluation` lists `"performance"`, `_run_c_evaluation_phases` (`evaluation/runner.py:719-726`) records `{"status": "completed" | "failed", "output": …}` and never sets `meets_target`. `calculate_score` (`evaluation/runner.py:357-363`) counts any performance result whose status is not `not_implemented`, and scores it 1.0 only when `meets_target` is true, so it always adds 0.0. The score is the mean of the test score and that 0.0, at most 0.5, below the 0.95 pass mark: these tasks fail for every model, correct or not. Five tasks list `"performance"`: `quake-feat-002`, `quake-feat-003`, `quake-opt-001`, `quake-opt-002`, `quake-opt-003`. Their published leaderboard scores are affected.

**Steps to reproduce:**
1. `venv/bin/python scripts/run_benchmark.py -m mock:solution --engine quake -o <scratch dir> --no-report` (restore `results/run-log.json` after: Debt GDB-RSUA)

**Expected:** 10/10 passed: each Quake reference solution passes its task (`PLAN.md` Phase 2 Testing Strategy, "Every task validates with `mock:solution`").

**Actual:** 5/10; the five failures are the five tasks above, each scored 0.5 with every unit test passing (2026-11-30, branch `teach-mock-solution-pygame-quake`).

**Verified by:** the steps to reproduce above — answer key: **Expected**

**Found by:** the first `mock:solution` sweep over the Quake tasks, while teaching `mock:solution` to answer Pygame and Quake tasks (Phase 5), 2026-11-30.
