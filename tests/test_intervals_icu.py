"""intervals.icu description-DSL writer + linter (TASK-0066, upstream FEAT-0083).

The writer must reproduce the canonical REQ-0189 grammar byte-identically and be
deterministic; the linter must flag the documented failure classes.
"""

from __future__ import annotations

import asyncio

import pytest

from yourtrainer_mcp import intervals_icu as dsl
from yourtrainer_mcp import workout as wk
from yourtrainer_mcp.intervals_icu import IntervalsIcuError

# The canonical example from your-trainer/REQ-0189.
CANONICAL_INTENT = {
    "name": "5x3 VO2 (HR)",
    "workout_type": "HR_ZONE",
    "warmup": {"duration_seconds": 600, "zone": "Z1", "label": "Warmup",
               "target_hr_zone": 1},
    "intervals": [
        {"repeat": 5, "intervals": [
            {"duration_seconds": 180, "zone": "Z4", "label": "On", "target_hr_zone": 4},
            {"duration_seconds": 120, "zone": "Z2", "label": "Off", "target_hr_zone": 2},
        ]},
    ],
    "cooldown": {"duration_seconds": 300, "zone": "Z1", "label": "Cooldown",
                 "target_hr_zone": 1},
}

CANONICAL_DSL = (
    "- Warmup 10m Z1 HR\n"
    "- 5x\n"
    "  - 3m Z4 HR\n"
    "  - 2m Z2 HR\n"
    "- Cooldown 5m Z1 HR"
)


def _run(coro):
    return asyncio.run(coro)


# ---- writer ----

def test_canonical_example_is_byte_identical():
    w = wk.build_workout(CANONICAL_INTENT)
    assert dsl.build_dsl(w) == CANONICAL_DSL


def test_writer_is_deterministic():
    w = wk.build_workout(CANONICAL_INTENT)
    assert dsl.build_dsl(w) == dsl.build_dsl(w)


def test_power_targets_and_ramp_and_cadence():
    w = wk.build_workout({
        "name": "P", "workout_type": "POWER",
        "warmup": {"duration_seconds": 600, "zone": "Z2", "label": "Warmup",
                   "target_power_percent": 45, "target_power_end_percent": 75},
        "intervals": [
            {"duration_seconds": 720, "zone": "Z3", "label": "SS",
             "target_power_percent": 90, "cadence_target": 90},
        ],
        "cooldown": {"duration_seconds": 300, "zone": "Z1", "label": "Cooldown",
                     "target_power_percent": 55},
    })
    assert dsl.build_dsl(w) == (
        "- Warmup 10m 45-75%\n"
        "- 12m 90% 90cad\n"
        "- Cooldown 5m 55%"
    )


def test_seconds_token_when_not_whole_minutes():
    w = wk.build_workout({
        "name": "S", "workout_type": "POWER",
        "warmup": {"duration_seconds": 90, "zone": "Z2", "label": "Warmup",
                   "target_power_percent": 50},
        "intervals": [{"duration_seconds": 45, "zone": "Z5", "label": "On",
                       "target_power_percent": 120}],
        "cooldown": {"duration_seconds": 3600, "zone": "Z1", "label": "Cooldown",
                     "target_power_percent": 50},
    })
    assert dsl.build_dsl(w).splitlines() == [
        "- Warmup 90s 50%",
        "- 45s 120%",
        "- Cooldown 1h 50%",
    ]


def test_route_workout_rejected():
    w = wk.build_workout({
        "name": "R", "workout_type": "ROUTE",
        "warmup": {"duration_seconds": 600, "zone": "Z2", "label": "Warmup"},
        "intervals": [{"duration_seconds": 600, "zone": "Z2", "label": "Ride"}],
        "cooldown": {"duration_seconds": 300, "zone": "Z1", "label": "Cooldown"},
    }) if "ROUTE" in wk.WORKOUT_TYPES else None
    if w is None:
        pytest.skip("ROUTE workout_type not modelled")
    with pytest.raises(IntervalsIcuError):
        dsl.build_dsl(w)


# ---- linter ----

def test_lint_clean_canonical():
    assert dsl.lint_dsl(CANONICAL_DSL) == []


def test_lint_empty():
    codes = {f["code"] for f in dsl.lint_dsl("   \n  ")}
    assert codes == {"empty"}


def test_lint_unparsable_line():
    codes = {f["code"] for f in dsl.lint_dsl("warmup ten minutes easy")}
    assert "unparsable" in codes


def test_lint_missing_duration():
    codes = {f["code"] for f in dsl.lint_dsl("- Warmup Z1 HR")}
    assert "no-duration" in codes


def test_lint_bad_hr_zone():
    codes = {f["code"] for f in dsl.lint_dsl("- 3m Z9 HR")}
    assert "hr-zone" in codes


def test_lint_power_over_range_and_cadence():
    findings = dsl.lint_dsl("- 5m 260% 200cad")
    codes = {f["code"] for f in findings}
    assert "power-range" in codes and "cadence-range" in codes


def test_lint_degenerate_ramp():
    codes = {f["code"] for f in dsl.lint_dsl("- 5m 90-90%")}
    assert "degenerate-ramp" in codes


# ---- over the MCP protocol ----

def test_tools_over_protocol():
    async def go():
        from fastmcp import Client
        async with Client(__import__("yourtrainer_mcp.server", fromlist=["mcp"]).mcp) as c:
            built = (await c.call_tool("build_intervals_icu_dsl_from_intent",
                                       {"intent": CANONICAL_INTENT})).data
            linted = (await c.call_tool("lint_intervals_icu_dsl",
                                        {"description": built["description"]})).data
            return built, linted

    built, linted = _run(go())
    assert built["description"] == CANONICAL_DSL
    assert linted["count"] == 0
