"""intervals.icu description-DSL writer + linter (TASK-0066, upstream FEAT-0083).

Two stateless capability tools for the Your Trainer → intervals.icu publish path:
- ``build_dsl`` — Workout (the build_workout-from-intent model) → intervals.icu
  description DSL. HR-Zone workouts emit ``Z{n} HR`` tokens (preserving zone
  semantics per the upstream REQ-0189), POWER workouts emit ``N%`` / ``N-N%``.
- ``lint_dsl`` — pre-publish sanity check on a DSL string.

Grammar follows the canonical example in your-trainer/REQ-0189:

    - Warmup 10m Z1 HR
    - 5x
      - 3m Z4 HR
      - 2m Z2 HR
    - Cooldown 5m Z1 HR

The **parse direction** (DSL → intent) deliberately stays in the Your Trainer
Kotlin app (offline tap-to-ride); this module only writes + lints. Deterministic:
same Workout → byte-identical DSL.
"""

from __future__ import annotations

import re

from .workout import Block, Repeat, Workout

_DSL_WORKOUT_TYPES = frozenset({"POWER", "HR_ZONE"})


class IntervalsIcuError(ValueError):
    """Raised when a workout can't be expressed as intervals.icu DSL."""


# --------------------------------------------------------------------------- #
# Writer
# --------------------------------------------------------------------------- #

def _duration_token(seconds: int) -> str:
    """Most compact whole-unit duration token (Ns / Nm / Nh)."""
    if seconds % 3600 == 0:
        return f"{seconds // 3600}h"
    if seconds % 60 == 0:
        return f"{seconds // 60}m"
    return f"{seconds}s"


def _target_token(b: Block, workout_type: str) -> str:
    if workout_type == "HR_ZONE":
        if b.target_hr_zone is None:
            raise IntervalsIcuError(f"HR-Zone block {b.label!r} missing target_hr_zone")
        return f"Z{b.target_hr_zone} HR"
    # POWER
    if b.target_power_percent is None:
        raise IntervalsIcuError(f"POWER block {b.label!r} missing target_power_percent")
    lo = b.target_power_percent
    hi = b.target_power_end_percent
    return f"{lo}-{hi}%" if hi is not None and hi != lo else f"{lo}%"


def _step_body(b: Block, workout_type: str) -> str:
    body = f"{_duration_token(b.duration_seconds)} {_target_token(b, workout_type)}"
    if b.cadence_target is not None:
        body += f" {b.cadence_target}cad"
    return body


def build_dsl(workout: Workout) -> str:
    """Serialise a Workout to an intervals.icu description-DSL string."""
    if workout.workout_type not in _DSL_WORKOUT_TYPES:
        raise IntervalsIcuError(
            f"intervals.icu DSL supports POWER and HR_ZONE workouts, not "
            f"{workout.workout_type!r}"
        )
    lines: list[str] = []
    label = {"WARMUP": "Warmup ", "COOLDOWN": "Cooldown "}

    def emit(items: list[Block | Repeat], depth: int) -> None:
        pad = "  " * depth
        for it in items:
            if isinstance(it, Repeat):
                lines.append(f"{pad}- {it.repeat}x")
                emit(it.intervals, depth + 1)
            else:
                prefix = label.get(it.interval_type, "")
                lines.append(f"{pad}- {prefix}{_step_body(it, workout.workout_type)}")

    emit(workout.intervals, 0)
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Linter
# --------------------------------------------------------------------------- #

_LINE_RE = re.compile(r"^(?P<indent>(?:  )*)- (?P<body>.+?)\s*$")
_REPEAT_RE = re.compile(r"^(\d+)x$")
_DUR_RE = re.compile(r"^(\d+)(s|m|h)$")
_POWER_RE = re.compile(r"^(\d+)(?:-(\d+))?%$")
_CAD_RE = re.compile(r"^(\d+)cad$")
_HRZONE_RE = re.compile(r"^Z(\d+)$")


def lint_dsl(description: str) -> list[dict]:
    """Sanity-check an intervals.icu DSL string before publish.

    Returns findings ``[{severity, code, message}]`` (severity error|warning|info),
    matching the convention of the other linters in this package.
    """
    findings: list[dict] = []

    def add(sev: str, code: str, msg: str) -> None:
        findings.append({"severity": sev, "code": code, "message": msg})

    lines = [ln for ln in description.splitlines() if ln.strip()]
    if not lines:
        add("error", "empty", "DSL is empty.")
        return findings

    for i, raw in enumerate(lines):
        m = _LINE_RE.match(raw)
        ctx = f"line {i + 1}"
        if m is None:
            add("error", "unparsable", f"{ctx}: not a valid DSL step line: {raw.strip()!r}")
            continue
        # Indentation must be a multiple of two spaces (enforced by the regex);
        # a non-multiple leaves leading spaces that fail the match above.
        body = m.group("body")

        if (rep := _REPEAT_RE.match(body)):
            if int(rep.group(1)) < 1:
                add("error", "repeat-count", f"{ctx}: repeat count must be >= 1.")
            continue

        tokens = body.split()
        # Strip leading label words (Warmup / Cooldown / free-text labels).
        had_duration = any(_DUR_RE.match(t) for t in tokens)
        if not had_duration:
            add("error", "no-duration", f"{ctx}: no duration token (Ns/Nm/Nh).")

        for t in tokens:
            d = _DUR_RE.match(t)
            if d and int(d.group(1)) <= 0:
                add("error", "zero-duration", f"{ctx}: duration {t} must be positive.")
            p = _POWER_RE.match(t)
            if p:
                lo = int(p.group(1))
                hi = int(p.group(2)) if p.group(2) else None
                if lo > 200 or (hi is not None and hi > 200):
                    add("warning", "power-range", f"{ctx}: power {t} exceeds 200% FTP.")
                if hi is not None and hi == lo:
                    add("warning", "degenerate-ramp",
                        f"{ctx}: ramp {t} has equal low/high; use a constant token.")
            c = _CAD_RE.match(t)
            if c and not (40 <= int(c.group(1)) <= 130):
                add("warning", "cadence-range", f"{ctx}: cadence {t} outside 40-130 rpm.")
            z = _HRZONE_RE.match(t)
            if z and not (1 <= int(z.group(1)) <= 5):
                add("error", "hr-zone", f"{ctx}: HR zone {t} out of range (Z1-Z5).")

    return findings
