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

The values `SNAPSHOT.yaml` carried for `title:`/`goal:` in **yourtrainer-mcp** before ADR-0018
made those fields derived from the notes. Recorded so the migration is lossless and
needs no per-item judgement: anything worth keeping can be mined from here later, and
it is legitimate for that never to happen.

1 value(s) replaced.

## TASK-0065 (`title`)

- **was:** Activity-file tools accept base64 alongside path (mobile / hosted compatibility) — inspect_activity_file / analyze_ride / analyze_route / adherence_scorecard each gain a document_base64 alternation alongside the existing path arg; ADR-0005 amended to list the two missing tools (analyze_route + adherence_scorecard.activity_path) and to record the 'exactly one of {path, base64}' canonical shape. Bulk tools (index_library / batch_inspect / library_statistics) stay path-only by design. Unblocks upstream your-trainer TASK-0613 (per-ride NP/IF/TSS/peak-power/decoupling) + TASK-0615 (adherence scorecard). Surfaced 2026-05-30 during your-trainer FEAT-0086 integration.
- **now:** Activity-file tools accept base64 alongside path (mobile / hosted compatibility) — inspect_activity_file / analyze_ride / analyze_route / adherence_scorecard

