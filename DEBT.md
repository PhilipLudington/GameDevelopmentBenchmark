# Project Debt

> **Written for Claude.** Precise for a later session, not easy reading. To review it, ask Claude to explain it in plain words and judge the explanation.

## [ ] Debt 1: One-off run scripts from the Feb runs

**Status:** Open
**Kind:** tooling
**Where:** `run_remaining.sh`, `run_sonnet45.sh`
**Due when:** touching `scripts/run_benchmark.py` · before Phase 8's on-demand runner lands

**Description:** Two shell scripts from the Feb 2026 runs on the retired Mac mini sit in the repo root. They hardcode `~/repos/GameDevelopmentBenchmark`, a fixed results folder and a hand-made list of 141 task IDs, so they work only for that one resumed run on that machine.

**Payment:** Fold what they do (source keys, resume a partial run from a list of missing tasks) into `scripts/run_benchmark.py` or Phase 8's runner, then delete both scripts.

**Found by:** planning-doc conversion on main, 2026-10-28 — Philip's call to file it.

---

## [x] Debt 2: README and DESIGN describe GitHub Actions CI that does not exist

**Status:** Paid
**Paid:** 2026-11-29, PR 11 (due: touching `DESIGN.md`): README's CI/CD section became "Checks and Runs" (the two wrappers, the corrected `tasks/*/*/*/` validation loop, runs started by hand), its project tree names the wrappers in place of `.github/workflows/`, and DESIGN.md's Compute list and unit-test cost line describe the local gates and on-demand runs
**Kind:** documentation
**Where:** `README.md:313`, `DESIGN.md:263`
**Due when:** touching `README.md` · touching `DESIGN.md` · before the leaderboard is hosted (Phase 8)

**Description:** README's CI/CD section names `ci.yml` and `benchmark.yml` workflows, and DESIGN.md plans on the GitHub Actions free tier. There is no `.github/` folder: CI moved to a local Mac mini (commit ca2684e), and that mini has since been retired in favour of on-demand runs on the main machine (`docs/decisions/2026-10-28-runs-on-demand-on-main-machine.md`).

**Payment:** Rewrite both sections to describe on-demand runs on the main machine and the gate wrappers from Phase 5.

**Found by:** planning-doc conversion on main, 2026-10-28.

---

## [ ] Debt GDB-RSUA: Every benchmark run, mock runs included, is written to the published run log

**Status:** Open
**Kind:** tooling
**Where:** `scripts/run_benchmark.py:334-351`, `CLAUDE.md` § Model runs
**Due when:** touching `scripts/run_benchmark.py` · before the Mac mini's 225-task `mock:solution` proof (Phase 5)

**Description:** `run_benchmark.py` appends a summary of every run to `results/run-log.json`, a committed file the leaderboard is built from, whatever the provider. A session's own `mock:solution` or `mock:pass` run (the only runs a session may start, per `CLAUDE.md` § Model runs) therefore changes a published file, and a later `update_leaderboard.py` would list the mock as a model. `CLAUDE.md` § Model runs also says to run `scripts/log_run.py` after a run, which appends the same run a second time.

**Payment:** Make logging a choice in `run_benchmark.py` (skip `mock` providers, or log only on request), and make `CLAUDE.md` § Model runs say which step logs a run, so a run is logged once.

**Found by:** the `mock:solution` sweeps while teaching `mock:solution` to answer Pygame and Quake tasks (Phase 5), 2026-11-30; both sweeps' log entries were reverted by hand.
