---
type: "[[test]]"
id: TST-0015
title: "intervals.icu DSL writer + linter suite (REQ-0189 byte-identical) — TASK-0066"
status: active
owner: user:edwin
created: 2026-06-01
updated: 2026-10-24
source: ["[[TASK-0066]]"]
scope: feature
level: unit
command: "pytest -q tests/test_intervals_icu.py"
entrypoint: "pytest -q tests/test_intervals_icu.py"
features: ["[[FEAT-0004]]"]
tasks: ["[[TASK-0066]]"]
artifacts: ["tests/test_intervals_icu.py", "src/yourtrainer_mcp/intervals_icu.py", "src/yourtrainer_mcp/server.py"]
evidence: ["226 passed (full suite); REQ-0189 canonical example renders byte-identically; both tools clean over the MCP client", "Re-run 2026-08-31 to clear a TEST-STALE gate: `.venv/bin/python -m pytest -q tests/test_intervals_icu.py` -> 13 passed in 1.01s. Only the declared entrypoint was run, not the full suite."]
related: []

---

# intervals.icu DSL writer + linter

## Purpose
Verify the two new capability tools for the Your Trainer → intervals.icu publish
path (TASK-0066, upstream FEAT-0083 Phase 2D): the writer reproduces the
canonical grammar from your-trainer/REQ-0189 byte-for-byte and is deterministic;
the linter flags the documented failure classes.

## Expected results
- **Writer** (`build_dsl`):
  - The REQ-0189 HR-Zone example renders **byte-identically**:
    ```
    - Warmup 10m Z1 HR
    - 5x
      - 3m Z4 HR
      - 2m Z2 HR
    - Cooldown 5m Z1 HR
    ```
  - Deterministic (same Workout → identical output).
  - POWER workouts emit `N%` / `N-N%` ramps and trailing `Ncad` cadence tokens.
  - Compact duration tokens: whole hours → `Nh`, whole minutes → `Nm`, else `Ns`.
  - Non-POWER/HR_ZONE (e.g. ROUTE) → `IntervalsIcuError`.
- **Linter** (`lint_dsl`): clean canonical → no findings; flags `empty`,
  `unparsable`, `no-duration`, out-of-range `hr-zone`, `power-range`,
  `cadence-range`, and `degenerate-ramp`.
- **Over the MCP protocol**: `build_intervals_icu_dsl_from_intent` returns the
  canonical DSL; `lint_intervals_icu_dsl` reports `count: 0` on it.

## Evidence
- `226 passed` (full suite; +13 new); ruff + mypy clean.
- Live tool count via `mcp.list_tools()` → 39.

## Out of scope (documented)
- DSL → workout **parsing** stays in the Your Trainer Kotlin app (offline
  tap-to-ride); a cross-repo round-trip fixture is deferred to the app side.

## Verification record (2026-10-24)

This note said `status: passing`, written by hand. A test that can be re-run records no verdict in its note: running the command is the verdict (ADR-0025, STATUSES.md `[[test]]`). So the status is now `active`, the run command is in `command:`, and `last_run:`, `exit_code:` and `last_verified:` are gone.

Run on 2026-10-24: 13 passed.
