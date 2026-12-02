# Three broken Pygame task tests are fixed, and their old scores stand (2026-12-01)

**Decided by:** Philip, 2026-12-01 · **Status:** Decided
**Led to:** Bug GDB-YYFY's fix (PR 16), the `LEADERBOARD.md` Task Changes entry of 2026-12-01
**Follows:** `2026-11-30-hollow-tasks-before-paid-run.md`

## What prompted it
Writing real reference solutions for 22 Pygame tasks (Bug GDB-YYFY) showed that three of
those tasks have tests no correct answer can pass:

- `snake-optimization-001`: one test crashes before any game code runs, because a late
  `from main import Direction` in the same function makes `Direction` a local name.
- `space-invaders-003`: every test places a bullet 20 pixels from the target shield block
  and runs one update, but one update moves a bullet less than 20 pixels, so it never
  reaches the block.
- `space-invaders-feature-001`: the test waits 45 seconds of play with no input for the
  mystery ship, but the idle player is usually shot dead first, and the ship never
  appears once the game is over. A correct answer passed about 1 run in 3.

Every model faced the same broken tests, so their published scores on these tasks read as
failures whatever they wrote.

## What we weighed
- **Fix the three tests in this item**, as little as possible, so a correct answer passes
  and the starting code still fails, and note the change on the leaderboard.
- **Ship the other 19 solutions now** and file the three tests as their own item.
- **Withdraw the three tasks**, taking the benchmark below 225 tasks and changing the
  published totals.

## What was decided
Philip chose the first: *"fix each of the 3 tests in this item, as little as possible,
with a dated LEADERBOARD.md Task Changes entry; their old scores stand"*. The tasks keep
their ids and prompts. Only the test lines that made a correct answer fail changed: the
`Direction` import moved to the top of the snake test file, the shield bullets start 5
pixels below or 15 pixels above the block, and the mystery-ship wait clears alien bullets
before each frame so the player lives through it.
