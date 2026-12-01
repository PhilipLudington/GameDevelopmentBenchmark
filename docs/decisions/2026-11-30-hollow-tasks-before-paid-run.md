# Hollow tasks are rebuilt before any paid model run (2026-11-30)

**Decided by:** Philip, 2026-11-30 · **Status:** Decided
**Led to:** `PLAN.md` Phase 6, where the two hollow-task rebuilds now come before the GPT re-runs and the full runs of current models
**Follows:** `2026-11-22-task-rules-are-the-truth.md`, `2026-11-29-rebuild-hollow-pong-tasks.md`

## What prompted it
Rebuilding the 9 hollow Pong tasks found 33 more Pygame tasks whose tests pass on their
unchanged starting code: `pong-001` and 32 tasks whose tests are the generator's
placeholder. Then the fix for the Quake performance tasks (Bug GDB-Q8SG) scored those
tasks on their tests alone, which showed `quake-opt-001` to `quake-opt-003` are hollow
too: their tests never compile the task's game code. On every one of these 36 tasks a
model that changes nothing gets full marks. `PLAN.md` Phase 6 listed their rebuild after
the tasks that spend money on model runs, so the first paid run would have scored 36
tasks that measure nothing.

## What we weighed
- **Fix them before the first paid run:** swap the order inside Phase 6. The Mac mini
  setup in Phase 5 is unaffected, because its check runs `mock:solution`, which answers
  each task with its own reference solution and cannot be fooled by hollow tests.
- **Fix them before the Mac mini setup:** move the rebuilds into Phase 5. The setup would
  wait behind a multi-day rebuild, with nothing gained over the first option.
- **Keep the order and leave the hollow tasks out of the paid run:** score that run on
  the other 189 tasks, note it on the leaderboard, and rebuild afterwards.

## What was decided
Philip chose the first option: rebuild the hollow Pygame and Quake tasks before any paid
model run. A paid run's scores should count only tasks that measure something, and the
rebuild does not hold up the machine setup. The two Phase 6 rebuild tasks now sit ahead
of the GPT re-runs and the full runs of current models, each marked due before any paid
model run.
