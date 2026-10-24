---
type: "[[test]]"
id: TST-0003
title: "FIT codec round-trip + FIT-activity read suite"
status: active
owner: user:edwin
created: 2026-05-29
updated: 2026-10-24
source: ["[[TASK-0020]]"]
scope: feature
level: unit
command: "pytest -q tests/test_fit.py"
entrypoint: "pytest -q tests/test_fit.py"
requirements: []
features: ["[[FEAT-0004]]"]
issues: []
tasks: ["[[TASK-0020]]", "[[TASK-0021]]"]
artifacts: ["tests/test_fit.py", "src/yourtrainer_mcp/fit.py", "src/yourtrainer_mcp/fit_workout.py"]
evidence: ["46 passed (full suite); fitparse cross-check parses our bytes"]
related: ["[[ADR-0001]]"]

---

# FIT codec round-trip + FIT-activity read suite

## Purpose
Verify the self-contained FIT binary codec: valid header/CRC, workout
encode→decode round-trip, and that the FIT-activity read path feeds the
inspector correctly (closing TASK-0021's FIT-read sub-item hermetically).

## Procedure
- `pytest -q tests/test_fit.py`
- Optional external cross-check: install `fitparse` and parse encoded bytes.

## Expected results
- Encoded files carry the `.FIT` signature and correct header + file CRC.
- Write→read preserves the per-second power profile within ≤0.5% FTP (integer
  %FTP quantisation); interval/ramp expansion is lossless under this check.
- A generated FIT activity (1 h @ 250 W) reads back through the built-in
  fallback to NP 250 / IF 1.0 / TSS 100; distance & altitude scaling correct.
- `fit.decode` rejects non-FIT input.

## Evidence
- `46 passed in 0.76s`; ruff + mypy clean.
- Cross-validation: `fitparse.FitFile` parses our encoded workout — correct
  `workout_step` count, `intensity` values (warmup/active), and `wkt_name`.

## Notes
- Compressed-timestamp headers and developer fields are out of scope for the
  built-in codec (use the `fitparse` extra). Real-world Garmin/Wahoo/TP sample
  validation + on-device import remain open for TASK-0020.

## Verification record (2026-10-24)

This note said `status: passing`, written by hand. A test that can be re-run records no verdict in its note: running the command is the verdict (ADR-0025, STATUSES.md `[[test]]`). So the status is now `active`, the run command is in `command:`, and `last_run:`, `exit_code:` and `last_verified:` are gone.

Run on 2026-10-24: 6 passed.
