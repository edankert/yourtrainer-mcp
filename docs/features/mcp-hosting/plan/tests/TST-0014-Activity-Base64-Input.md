---
type: "[[test]]"
id: TST-0014
title: "Activity tools: path | base64 alternation suite (TASK-0065)"
status: active
owner: user:edwin
created: 2026-05-31
updated: 2026-10-24
source: ["[[TASK-0065]]"]
scope: feature
level: unit
command: "pytest -q tests/test_activity_input.py"
entrypoint: "pytest -q tests/test_activity_input.py"
features: ["[[FEAT-0002]]"]
tasks: ["[[TASK-0065]]"]
artifacts: ["tests/test_activity_input.py", "src/yourtrainer_mcp/activity.py", "src/yourtrainer_mcp/server.py"]
evidence: ["213 passed (full suite); base64 inspect over the MCP client -> TSS 100"]
related: ["[[ADR-0005]]"]

---

# Activity tools: path | base64 alternation

## Purpose
Verify single-activity tools accept inline base64 alongside path (hosted/mobile)
per TASK-0065 / the ADR-0005 addendum.

## Expected results
- `parse_activity_data(bytes, fmt)` parses fit/tcx/gpx; rejects non-activity fmt.
- `_activity_points`: path-only works; base64-only works; both -> error; neither
  -> error; malformed base64 -> error; oversize -> error; format mismatch
  (e.g. a ZWO) -> unsupported; `source_format` override honoured.
- Over the MCP protocol: `inspect_activity_file(document_base64=...)` yields a
  valid summary (1 h @ FTP -> TSS 100); both-args -> tool error; `detect_file`
  base64 detects `fit`.

## Evidence
- `213 passed`; ruff + mypy clean.

## Verification record (2026-10-24)

This note said `status: passing`, written by hand. A test that can be re-run records no verdict in its note: running the command is the verdict (ADR-0025, STATUSES.md `[[test]]`). So the status is now `active`, the run command is in `command:`, and `last_run:`, `exit_code:` and `last_verified:` are gone.

Run on 2026-10-24: 14 passed.
