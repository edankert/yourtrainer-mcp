---
type: "[[reference]]"
id: REFERENCE-SNAPSHOT-FIELD-MIGRATION
title: "Snapshot field migration record: values replaced when title/goal became derived"
status: active
owner: user:edwin
created: 2026-08-04
updated: 2026-08-04
scope: "project"
source: ["FEAT-0022", "TASK-0084", "ADR-0018"]
related: []
---

# Snapshot field migration record

Every `title:`/`goal:` value **yourtrainer-mcp**'s `SNAPSHOT.yaml` carried before ADR-0018 made those
fields derived, where it differed from the note that now supplies it. Includes entries
later removed by retention, so this is the complete replaced set, not just the survivors.

Reconstructed from `b780b485~1` after the first pass wrote an incomplete record: the rollout
re-ran the recorder *after* migrating, when there was no drift left to capture.

3 value(s) replaced.

## TASK-0065 (`title`)

- **was:** Activity-file tools accept base64 alongside path (mobile / hosted compatibility) — inspect_activity_file / analyze_ride / analyze_route / adherence_scorecard each gain a document_base64 alternation alongside the existing path arg; ADR-0005 amended to list the two missing tools (analyze_route + adherence_scorecard.activity_path) and to record the 'exactly one of {path, base64}' canonical shape. Bulk tools (index_library / batch_inspect / library_statistics) stay path-only by design. Unblocks upstream your-trainer TASK-0613 (per-ride NP/IF/TSS/peak-power/decoupling) + TASK-0615 (adherence scorecard). Surfaced 2026-05-30 during your-trainer FEAT-0086 integration.
- **now:** Activity-file tools accept base64 alongside path (mobile / hosted compatibility) — inspect_activity_file / analyze_ride / analyze_route / adherence_scorecard

## TASK-0066 (`title`)

- **was:** intervals.icu DSL writer + linter — build_intervals_icu_dsl_from_intent + lint_intervals_icu_dsl. Two new stateless capability tools that the Your Trainer app's intervals.icu publish path depends on (FEAT-0083 Phase 2D). Writer converts structured intent → intervals.icu description DSL with Z*-HR tokens for HR-Zone workouts (preserves Your Trainer REQ-0189), %FTP for power workouts. Linter sanity-checks DSL before publish. Parse direction stays Kotlin-only in the Your Trainer app — see TASK-0066 § 'Why this lives here, not in the app'.
- **now:** intervals.icu DSL writer + linter — build_intervals_icu_dsl_from_intent + lint_intervals_icu_dsl

## ADR-0005 (`title`)

- **was:** File transfer: paths for local files, base64 for binary
- **now:** File transfer: paths for local files, base64 for binary in/out

