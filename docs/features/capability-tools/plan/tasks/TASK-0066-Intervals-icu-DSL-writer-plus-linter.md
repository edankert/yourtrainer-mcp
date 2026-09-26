---
type: "[[task]]"
id: TASK-0066
aliases: ["TASK-0066"]
title: "intervals.icu DSL writer + linter — build_intervals_icu_dsl_from_intent + lint_intervals_icu_dsl"
status: done
phase: "[[PHASE-001-Initial-Launch]]"
owner: user:edwin
created: 2026-06-01
updated: 2026-06-01
source: ["external: ../your-trainer/docs/features/FEAT-0083-IntervalsIcuIntegration.md"]
implements: ["[[FEAT-0004]]"]
fixes: []
tests: ["[[TST-0015]]"]
effort: M
parent: "[[FEAT-0004]]"
---

# TASK-0066 — intervals.icu DSL writer + linter

Two new tools on the cycling-tools MCP that the Your Trainer app's
intervals.icu publish path depends on (FEAT-0083 Phase 2D).
Stateless, no auth — same pattern as the other workout-builder /
linter tools in this feature.

## Tools

### `build_intervals_icu_dsl_from_intent`

**Signature**: `(intent: WorkoutIntent) → { description: string }`

Convert a structured workout intent (the same shape that
`build_workout_from_intent` in TASK-0023 accepts) into an
intervals.icu description-DSL string suitable for `POST
/api/v1/athlete/{id}/workouts` against intervals.icu.

DSL token coverage required for v1:
- Power tokens: `N%` and `N-N%` (ramp). Default; produced when the
  intent's body intervals carry `target_power_percent`.
- HR tokens: `ZN HR` (Z1–Z5 with `HR` suffix). Produced when the
  intent flags the workout as HR-Zone (Your Trainer's
  `workoutType=HR_ZONE`). Required to preserve HR-Zone semantics
  per Your Trainer's [[external: ../your-trainer/docs/requirements/REQ-0189-IntervalsIcuHrZoneViaDsl.md]].
- Cadence tokens: `Ncad` / `Ncad-Ncad`. Optional, emitted when
  `cadence_target` present.
- Repeats: see the grammar-form note below.
- Duration units: `Ns`, `Nm`, `Nh` (whichever is most compact for
  the duration).
- Warmup / cooldown framed with `- Warmup` / `- Cooldown` labels.

> **Grammar-form decision (implementation).** This stub paraphrased
> repeats as inline `Nx ( … )`, but the canonical example in
> [[external: ../your-trainer/docs/requirements/REQ-0189-IntervalsIcuHrZoneViaDsl.md]]
> uses the **indented bullet form** — `- Nx` followed by two-space-
> indented child steps. We implemented REQ-0189's indented form (it is
> the authoritative grammar and the shape the Kotlin parser consumes);
> the writer reproduces that example byte-for-byte (TST-0015). Repeat
> groups nest.

Deterministic: same input → byte-identical DSL across runs.

### `lint_intervals_icu_dsl`

**Signature**: `(description: string) → { findings: Finding[] }`

Sanity check on a DSL string before publish. Mirrors the existing
`lint_workout(ytw)` tool (TASK-0025), scoped to the intervals.icu
DSL format.

Checks required for v1:
- Parses cleanly (no syntax errors).
- All durations resolve to non-zero positive integers.
- Repeat blocks have valid `Nx` counts (≥ 1).
- HR tokens use valid `Z1`-`Z5` plus `HR` suffix; no `Z6+`.
- Power tokens stay within sensible bounds (warn on > 200% FTP).
- Cadence tokens stay within sensible bounds (warn on < 40 or > 130
  rpm).
- Ramp blocks have ordered `low-high` (warn on degenerate `N-N%`
  where low == high).

Findings are tagged `error` | `warning` | `info` — same convention
as other linters in this feature.

## Why this lives here, not in the app

The Your Trainer app keeps the **parse direction** (DSL → intent) in
Kotlin for offline-capable tap-to-ride from cached workouts. The
**write direction** + **lint** are exposed via MCP so:

1. AI Coach can author workouts targeting intervals.icu without
   needing a separate DSL implementation.
2. The app's publish path is auditable — the network proxy can
   verify the publish sequence (app → MCP serialise → MCP lint →
   intervals.icu POST), and the lint step refuses to ship malformed
   DSL.
3. Future iOS port + web app share the same writer.

## Acceptance

- [x] `build_intervals_icu_dsl_from_intent` reuses the documented
      `build_workout_from_intent` intent shape (input); output schema
      `{ format, description, summary }` documented in the tool docstring.
- [~] Token classes verified by the writer test matrix (TST-0015). The
      full **parse → build → parse** round-trip against the reference
      DSL parser stays a **cross-repo handoff**: the Kotlin parser
      (Your Trainer FEAT-0083) owns the reference fixtures, so the
      round-trip assertion lives app-side. Tracked in Out of scope.
- [x] HR-Zone intents emit `ZN HR` tokens (verifies REQ-0189 on the
      writer side) — byte-identical canonical example in TST-0015.
- [x] Power intents emit `N%` / `N-N%` tokens, not zone names.
- [x] Deterministic: same intent → byte-identical DSL across runs.
- [x] `lint_intervals_icu_dsl` returns structured `findings`
      (`{severity, code, message}`) matching the existing linter shape;
      covers the v1 check list above.
- [x] Hermetic unit tests for both tools — no network (TST-0015).
- [x] Stateless: no per-call state retained between invocations.
- [x] Both tools registered in the MCP capability catalogue (39 tools)
      + documented in `INTEGRATION.md`.

## Out of scope

- The **parse direction** (`parse_intervals_icu_dsl`). Lives in the
  Your Trainer app as Kotlin; we deliberately don't duplicate. See
  Your Trainer FEAT-0083 § "intervals.icu DSL parser" for the
  rationale.
- Running / pace tokens. Your Trainer is cycling-only; if the writer
  ever encounters a pace target it errors out rather than emitting
  invalid output.
- Bulk endpoints. The Your Trainer publish flow is deliberately
  per-item; the linter accepts a single description, not a batch.
- `describe_intervals_icu_workout` and `roundtrip_intervals_icu_dsl`
  (proposed v2.2 AI-Coach-side conveniences) — separate tasks if/when
  needed.

## Related

- Implements [[FEAT-0004]] capability tools.
- Cross-repo dependency: Your Trainer FEAT-0083 Phase 2D publish
  flow ([[external: ../your-trainer/docs/features/FEAT-0083-IntervalsIcuIntegration.md]]).
- Mirrors TASK-0023 (build_workout_from_intent) and TASK-0025
  (workout linter) — same architectural pattern, different output
  format.
- Honours [[external: ../your-trainer/docs/requirements/REQ-0189-IntervalsIcuHrZoneViaDsl.md]]
  on the writer side.
