---
type: "[[change]]"
id: CHG-20260601-20
title: "intervals.icu DSL writer + linter tools (upstream FEAT-0083) — TASK-0066"
status: merged
owner: user:edwin
created: 2026-06-01
updated: 2026-06-01
source: []
commit: ""
pr: ""
impacts: ["mcp-server", "capability-tools"]
issues: []
features: ["[[FEAT-0004]]"]
related: ["[[TASK-0066]]", "[[TST-0015]]", "[[TASK-0023]]", "[[TASK-0025]]"]
---

# intervals.icu DSL writer + linter (TASK-0066)

## Summary
Added the two stateless capability tools the Your Trainer app's intervals.icu
publish path depends on (upstream FEAT-0083 Phase 2D), taking the MCP from 37 to
**39 tools**:

- **`build_intervals_icu_dsl_from_intent(intent)`** — renders the same
  `workout-intent` shape accepted by `build_workout_from_intent` into an
  intervals.icu description-DSL string. POWER workouts emit `N%` / `N-N%`
  (ramp); HR_ZONE workouts emit `Z{n} HR` (preserves Your Trainer REQ-0189);
  optional `cadence_target` → trailing `Ncad`. Compact duration tokens
  (`Nh`/`Nm`/`Ns`). Deterministic.
- **`lint_intervals_icu_dsl(description)`** — pre-publish sanity check returning
  `findings` (`{severity, code, message}`), same shape as `lint_workout`. Flags
  unparsable lines, missing/zero durations, bad repeat counts, out-of-range HR
  zones, implausible power/cadence, and degenerate ramps.

- **Core:** new `src/yourtrainer_mcp/intervals_icu.py` (`build_dsl` + `lint_dsl`,
  `IntervalsIcuError`). Reuses the existing `workout.build_workout` model — no
  new workout primitives.

## Grammar-form decision
The TASK-0066 stub paraphrased repeats as inline `Nx ( … )`, but the canonical
example in your-trainer/REQ-0189 uses the **indented bullet form** (`- Nx` with
two-space-indented children). We implemented REQ-0189's form — it is the
authoritative grammar and the shape the app's Kotlin parser consumes — and the
writer reproduces that example byte-for-byte. Documented in the task note.

## Why
Unblocks upstream `your-trainer` FEAT-0083: the AI Coach can author workouts
targeting intervals.icu and the app's publish path (app → MCP serialise → MCP
lint → intervals.icu POST) gains an auditable, malformed-DSL-refusing lint step,
without duplicating a DSL writer per client. The reverse **parse** direction
stays Kotlin-only in the app (offline tap-to-ride) by design.

## Documentation Coverage (All Types Considered)
- features: updated (FEAT-0004)
- tasks: updated (TASK-0066 → done; grammar-form note + acceptance)
- issues: not-applicable
- tests: new (TST-0015; tests/test_intervals_icu.py — writer + linter + protocol)
- decisions: not-applicable (existing ADR-0003 capability-tools scope covers it)
- risks: not-applicable (no new dependency/env/path; stateless)
- changes: new (this note)
- snapshot: updated (TASK 66→done, TST-0015, metrics 63/66 tasks, 15/15 tests)

## Verification
- `pytest -q` → 226 passed (+13). ruff + mypy clean.
- `mcp.list_tools()` → 39 tools.
- REQ-0189 canonical HR-Zone example renders byte-identically; both tools clean
  over the in-memory FastMCP client.

## Follow-up
- Cross-repo: the parse → build → parse round-trip assertion lives app-side
  against the Kotlin reference fixtures (Your Trainer FEAT-0083). Hand off the
  canonical DSL fixtures when that work starts.
- Redeploy to the live box and confirm `build_intervals_icu_dsl_from_intent`
  responds end-to-end.
