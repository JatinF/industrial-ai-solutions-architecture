"""Deterministic downtime reasoner for PRESS-220.

The thresholds are copied from the synthetic manual HYD-14. They were not
fitted on customer equipment. No model is called.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from services.models import (
    Citation,
    InventoryPosition,
    MaintenanceRecord,
    Recommendation,
    Sample,
)
from services.redact import redact

PRESSURE_LIMIT_BAR = 140.0
OIL_TEMP_LIMIT_C = 65.0
SEAL_AGE_DAYS = 300
REQUIRED_SAMPLES = 3
MARKER = "SYN-HYD-14-STRAINER"
SEAL_SKU = "SEAL-KIT-220"
SERVO_SKU = "SERVO-VALVE-14"
SEAL_COMPONENT = "main-cylinder-seal"


def seal_age_days(records: list[MaintenanceRecord], now: datetime) -> int | None:
    closed = [
        record.closed_on
        for record in records
        if record.component == SEAL_COMPONENT and record.closed_on is not None
    ]
    if not closed:
        return None
    latest = max(closed)
    return (now - latest).days


def pressure_pattern(samples: list[Sample]) -> bool:
    if len(samples) < REQUIRED_SAMPLES:
        return False
    window = samples[-REQUIRED_SAMPLES:]
    low = all(sample.pressure_bar < PRESSURE_LIMIT_BAR for sample in window)
    hot = window[-1].oil_temp_c > OIL_TEMP_LIMIT_C
    return low and hot


def stale(samples: list[Sample], now: datetime, stale_after_s: int) -> bool:
    if not samples:
        return True
    newest = max(sample.ts for sample in samples)
    return (now - newest).total_seconds() > stale_after_s


def recommendation_summary(age: int) -> str:
    return (
        "HYD-14: main pressure is under 140 bar and oil temperature is above 65 C. "
        f"The main cylinder seal is {age} days old. Stage {SEAL_SKU}. "
        f"Do not issue {SERVO_SKU} while crib quantity is 0. "
        "Supervisor approval is required before the work order is written."
    )


def draft(
    *,
    recommendation_id: str,
    alert_id: str,
    asset_id: str,
    requested_by: str,
    code: str,
    hypothesis: str,
    summary: str,
    citations: list[Citation],
    tool_trace: list[str],
    approval: Literal["pending", "approved", "rejected", "not_required"],
    work_order_id: str | None,
) -> Recommendation:
    return Recommendation(
        recommendation_id=recommendation_id,
        alert_id=alert_id,
        asset_id=asset_id,
        requested_by=requested_by,
        code=code,
        hypothesis=hypothesis,
        summary=redact(summary),
        citations=citations,
        tool_trace=tool_trace,
        approval=approval,
        work_order_id=work_order_id,
    )


def servo_is_stocked(inventory: dict[str, InventoryPosition]) -> bool:
    position = inventory.get(SERVO_SKU)
    return position is not None and position.qty > 0
