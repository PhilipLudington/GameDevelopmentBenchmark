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

## [x] Bug GDB-YYFY: 22 Pygame tasks ship their starting code as the reference solution

**Status:** Fixed

**System:** Pygame reference solutions — the `solution/main.py` of each task below

**Description:** In 22 Pygame tasks, `solution/main.py` is byte-for-byte the same file as `game/main.py`. Their tests fail on that code (the tasks do measure something), so the reference solution fails its own tests and `mock:solution` cannot pass them. The 22 are `breakout-feature-001` to `-007`, `breakout-mini-001` (all added in d7314cf), and `snake-feature-003` to `-005`, `snake-mini-001`, `snake-optimization-001`, `space-invaders-002` to `-004`, `space-invaders-feature-001` to `-004`, `space-invaders-mini-001`, `space-invaders-optimization-001` (all added in 0b37687). Plain and `--strict` validation pass them, since they only check that `solution/` holds a source file.

**Steps to reproduce:**
1. `for d in tasks/pygame/*/*/; do cmp -s "$d/solution/main.py" "$d/game/main.py" && echo "$d"; done | wc -l`
2. `venv/bin/python scripts/run_benchmark.py -m mock:solution --engine pygame -o <scratch dir> --no-report` (it also appends to `results/run-log.json`; restore that file after: Debt GDB-RSUA)

**Expected:** 0 from step 1, and 165/165 passed from step 2 (`PLAN.md` Phase 1 Testing Strategy: "reference solution passes, broken code fails").

**Actual:** 22 from step 1, and 143/165 from step 2; the 22 failures are exactly step 1's tasks (2026-11-30, branch `teach-mock-solution-pygame-quake`).

**Verified by:** the steps to reproduce above — answer key: **Expected**

**Found by:** the first `mock:solution` sweep over the Pygame tasks, while teaching `mock:solution` to answer Pygame and Quake tasks (Phase 5), 2026-11-30.

**Fix:** Each of the 22 tasks has a real `solution/main.py` that does what its prompt asks. Three task tests could not pass on any correct answer, and each is fixed as little as possible so the reference solution passes and the starting code still fails (Philip, 2026-12-01, PR 16; `docs/decisions/2026-12-01-fix-three-broken-pygame-tests.md`): `snake-optimization-001` imports `Direction` at the top of its test file instead of late in the test that uses it; `space-invaders-003` starts its bullets 5 px below or 15 px above the target block, close enough to reach it in one update; `space-invaders-feature-001` clears alien bullets before each frame of its 45-second mystery-ship wait so the idle player lives through it. Their old scores stand, and `LEADERBOARD.md` § Task Changes notes the three tasks (2026-12-01). The 88 further hollow Pygame tasks found here are on the `PLAN.md` Phase 6 hollow-task line, not fixed here.

**Test:** `tests/tasks/test_pygame_reference_solutions.py`

---

## [x] Bug GDB-Q8SG: Quake tasks scored on performance can never score above 0.5

**Status:** Fixed

**System:** C task scoring — `evaluation/runner.py` `_run_c_evaluation_phases` and `calculate_score`

**Description:** For a Quake task whose `task.json` `evaluation` lists `"performance"`, `_run_c_evaluation_phases` (`evaluation/runner.py:719-726`) records `{"status": "completed" | "failed", "output": …}` and never sets `meets_target`. `calculate_score` (`evaluation/runner.py:357-363`) counts any performance result whose status is not `not_implemented`, and scores it 1.0 only when `meets_target` is true, so it always adds 0.0. The score is the mean of the test score and that 0.0, at most 0.5, below the 0.95 pass mark: these tasks fail for every model, correct or not. Five tasks list `"performance"`: `quake-feat-002`, `quake-feat-003`, `quake-opt-001`, `quake-opt-002`, `quake-opt-003`. Their published leaderboard scores are affected.

**Steps to reproduce:**
1. `venv/bin/python scripts/run_benchmark.py -m mock:solution --engine quake -o <scratch dir> --no-report` (restore `results/run-log.json` after: Debt GDB-RSUA)

**Expected:** 10/10 passed: each Quake reference solution passes its task (`PLAN.md` Phase 2 Testing Strategy, "Every task validates with `mock:solution`").

**Actual:** 5/10; the five failures are the five tasks above, each scored 0.5 with every unit test passing (2026-11-30, branch `teach-mock-solution-pygame-quake`).

**Verified by:** the steps to reproduce above — answer key: **Expected**

**Found by:** the first `mock:solution` sweep over the Quake tasks, while teaching `mock:solution` to answer Pygame and Quake tasks (Phase 5), 2026-11-30.

**Fix:** `_run_c_evaluation_phases` records the C performance phase as `{"status": "not_implemented"}`, as the Python path does, so `calculate_score` skips it and a C task is scored on its tests alone; `make compare` is no longer run, since it measures nothing about the model's code (`DESIGN.md` § Task Validation Rules: speed is judged by the tests, not wall-clock time). The published scores stand, and `LEADERBOARD.md` § Task Changes notes the five tasks (2026-11-30). After the fix, `mock:solution --engine quake` passes 10/10.

**Test:** `tests/evaluation/test_c_scoring.py`

---

## [ ] Bug GDB-79TY: Regenerating the leaderboard replaces the published rows with whatever runs this machine holds

**Status:** Open
**Deferred:** Phase 6 — Leaderboard source line

**System:** leaderboard build — `scripts/update_leaderboard.py` `load_all_results`, `main`

**Description:** `update_leaderboard.py` reads every `results/runs/<run id>/` folder (`load_all_results`, `scripts/update_leaderboard.py:57`), and those folders are gitignored (`.gitignore:51`), so each machine holds its own set. `CLAUDE.md` § Model runs says the board is regenerated after a run from `results/run-log.json`, which is committed, but the script never reads that file. On this machine the folders hold January `claude:*` runs and not the February `anthropic:*` / `openai:*` runs the published board shows, so a regeneration drops all four published rows.

**Steps to reproduce:**
1. `venv/bin/python scripts/update_leaderboard.py`
2. `git diff --stat LEADERBOARD.md results/leaderboard.json`, then `git checkout LEADERBOARD.md results/leaderboard.json`

**Expected:** only the lines that the change being published alters (for example a new Task Changes entry) differ.

**Actual:** every ranking row is replaced: the four published models are gone and `claude:haiku`, `claude:opus` and `claude:sonnet` take their place, the header reads `Benchmark vunknown`, and `results/leaderboard.json` changes by about 470 lines (2026-11-30, branch `fix/c-task-scoring`).

**Verified by:** the steps to reproduce above — answer key: **Expected**

**Found by:** regenerating `LEADERBOARD.md` for Bug GDB-Q8SG's Task Changes note, 2026-11-30; the note was written by hand instead.
