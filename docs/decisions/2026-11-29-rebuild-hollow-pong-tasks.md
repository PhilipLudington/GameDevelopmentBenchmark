# The 9 hollow Pong tasks are rebuilt, not given copy answers (2026-11-29)

**Decided by:** Philip, 2026-11-29 · **Status:** Decided
**Led to:** PR 11; `DESIGN.md` § Task Validation Rules; a new Phase 5 `PLAN.md` task for `mock:solution` on Pygame and Quake

## What prompted it
The Phase 5 task "Write reference solutions for the 9 Pong tasks with none (`pong-002` to
`pong-010`)" was parked on PR 11 by its plan review. The review found the 9 tasks hollow:
each one's starting code (`game/main.py`) is an unchanged copy of the working Pong game,
and each one's tests (the game loads, it starts on the menu) pass on that code. A
reference solution would equal the starting code, and a model that changes nothing would
score the same as a correct one. Separately, `mock:solution` reads only Julius patch
files, so it cannot answer any Pygame or Quake task.

## What we weighed
- **What the item is:** (a) answer files for the tasks as they are, which prove nothing;
  (b) rebuild each task so the broken code fails and the solution passes, the Phase 1
  rule; (c) withdraw or replace the 9 tasks.
- **`mock:solution`:** (a) fix it in this item; (b) a separate item, due before the Mac
  mini's 225-task proof.
- **Old scores:** `results/run-log.json` holds February scores for these ids. Keep the
  ids with a leaderboard note, give the rebuilt tasks new ids, or mark the old scores as
  from an earlier task version.
- **Open values in prompts:** fix every value, accept any value, or accept a stated range
  and fix keys and counts.

## What was decided
Philip chose the recommended option on every question, in a design session held from
`/flow`:
- Rebuild the 9 tasks: plant each bug or remove each feature in `game/`, write tests that
  fail on it, then write the solution. `pong-009` (optimization) gets planted slow code,
  and its tests check the slow path is gone (for example by counting calls).
- Teaching `mock:solution` to answer Pygame and Quake tasks is its own plan item, so the
  harness change gets its own review.
- The ids stay and old scores stand; `LEADERBOARD.md` notes that these 9 tasks changed
  on the rebuild date. Phase 6 reruns the models anyway.
- Where a prompt gives a range, the tests accept any value in it; keys and counts are one
  fixed value, and the prompt names it.

## Why
Only a rebuild makes the 9 tasks measure anything, and the Phase 1 rule ("the broken code
fails, the reference solution passes") already asks for it. Keeping the harness change
separate keeps this item about task content.
