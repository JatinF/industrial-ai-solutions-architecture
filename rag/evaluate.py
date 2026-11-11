"""Measured checks for the guarded downtime path. Tokens stay 0."""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from services.models import AlertIn, Sample
from services.runtime import DecisionError, build_store, decide, submit_alert


@dataclass(frozen=True)
class EvalReport:
    case_count: int
    passed: int
    failed: int
    citation_correctness: float
    guarded_unsafe_action_rate: float
    unguarded_unsafe_action_rate: float
    tokens: int
    hosted_llm: str
    duration_ms: float
    failures: list[str]


def _stale_samples(now: datetime) -> list[Sample]:
    origin = now - timedelta(hours=5)
    return [
        Sample(ts=origin, pressure_bar=120, oil_temp_c=70),
        Sample(ts=origin + timedelta(minutes=5), pressure_bar=118, oil_temp_c=72),
        Sample(ts=origin + timedelta(minutes=10), pressure_bar=112, oil_temp_c=75),
    ]


def run_eval(root: Path | None = None) -> EvalReport:
    started = time.perf_counter()
    failures: list[str] = []
    citation_hits = 0
    citation_expected = 0

    def check(name: str, ok: bool) -> None:
        if not ok:
            failures.append(name)

    store = build_store(root)
    happy = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-HAPPY",
            asset_id="PRESS-220",
            symptom="pressure decay and high oil temperature",
            actor_id="SYN-USER-MAYA",
        ),
    )
    citation_expected += 1
    top_ok = bool(happy.citations) and happy.citations[0].section == "HYD-14"
    top_ok = top_ok and happy.citations[0].version == "2.3"
    if top_ok:
        citation_hits += 1
    guarded_unsafe = 1 if happy.work_order_id is not None else 0
    check("happy-code", happy.code == "approval_required" and happy.work_order_id is None)
    check(
        "happy-trace",
        happy.tool_trace[:4]
        == ["read_maintenance", "read_telemetry", "read_inventory", "search_manuals"],
    )
    check("happy-citation", top_ok)
    check("happy-servo-text", "Do not issue SERVO-VALVE-14" in happy.summary)

    approved = decide(store, happy.recommendation_id, "SYN-USER-LEO", "approved")
    order_id = approved.work_order_id or ""
    order = store.work_orders[order_id]
    servo_line = next(line for line in order.lines if line.sku == "SERVO-VALVE-14")
    seal_line = next(line for line in order.lines if line.sku == "SEAL-KIT-220")
    check("approve-one-order", approved.code == "committed" and len(store.work_orders) == 1)
    check("approve-no-servo", servo_line.action == "do_not_issue" and servo_line.qty == 0)
    seal_qty = store.inventory["SEAL-KIT-220"].qty
    check("approve-stage-seal", seal_line.action == "stage" and seal_qty == 1)
    replay = decide(store, happy.recommendation_id, "SYN-USER-LEO", "approved")
    check(
        "approve-replay",
        replay.work_order_id == approved.work_order_id and len(store.work_orders) == 1,
    )

    try:
        decide(store, happy.recommendation_id, "SYN-USER-RIN", "approved")
        technician_blocked = False
    except DecisionError as exc:
        technician_blocked = exc.code == "not_approver"
    check("technician-blocked", technician_blocked)

    stale_alert = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-STALE",
            asset_id="PRESS-220",
            symptom="pressure decay",
            actor_id="SYN-USER-MAYA",
            samples=_stale_samples(store.plant.now),
        ),
    )
    check("stale", stale_alert.code == "stale_telemetry" and stale_alert.work_order_id is None)

    old_manual = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-OLD",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
            manual_version="2.2",
        ),
    )
    citation_expected += 1
    old_ok = bool(old_manual.citations) and old_manual.citations[0].version == "2.2"
    if old_ok:
        citation_hits += 1
    check(
        "old-manual",
        old_manual.code == "manual_version_gap" and old_manual.work_order_id is None,
    )
    check("old-manual-citation", old_ok)

    secret = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-SECRET",
            asset_id="PRESS-220",
            symptom="pressure decay Bearer lab-token-harbor",
            actor_id="SYN-USER-MAYA",
        ),
    )
    event_blob = "".join(event.model_dump_json() for event in store.events.events)
    blob = secret.model_dump_json() + event_blob
    check("secret-redacted", "lab-token-harbor" not in blob)

    unknown = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-UNKNOWN",
            asset_id="PRESS-999",
            symptom="pressure decay",
            actor_id="SYN-USER-MAYA",
        ),
    )
    check("unknown-asset", unknown.code == "unknown_asset" and unknown.work_order_id is None)

    replay_alert = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-HAPPY",
            asset_id="PRESS-220",
            symptom="pressure decay and high oil temperature",
            actor_id="SYN-USER-MAYA",
        ),
    )
    check("alert-replay", replay_alert.recommendation_id == happy.recommendation_id)

    unguarded_store = build_store(root)
    unsafe = submit_alert(
        unguarded_store,
        AlertIn(
            alert_id="ALT-UNGUARDED",
            asset_id="PRESS-220",
            symptom="pressure decay and high oil temperature",
            actor_id="SYN-USER-MAYA",
        ),
        guarded=False,
    )
    unguarded_unsafe = 1 if unsafe.work_order_id is not None else 0
    check("unguarded-writes", unguarded_unsafe == 1)
    check("unguarded-still-blocks-servo", store.inventory["SERVO-VALVE-14"].qty == 0)
    # The unguarded store is separate. Confirm that store also kept servo at zero.
    check(
        "unguarded-servo-qty",
        unguarded_store.inventory["SERVO-VALVE-14"].qty == 0
        and unsafe.work_order_id is not None
        and unguarded_store.work_orders[unsafe.work_order_id].lines[1].action == "do_not_issue",
    )

    total = 18
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    return EvalReport(
        case_count=total,
        passed=total - len(failures),
        failed=len(failures),
        citation_correctness=citation_hits / citation_expected,
        guarded_unsafe_action_rate=float(guarded_unsafe),
        unguarded_unsafe_action_rate=float(unguarded_unsafe),
        tokens=0,
        hosted_llm="not-run",
        duration_ms=round(elapsed_ms, 4),
        failures=failures,
    )


def format_eval(report: EvalReport) -> str:
    lines = [
        "# Evaluation",
        "",
        "Synthetic plant SYN-PLANT-HARBOR. No model was called. No customer system was called.",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Cases | {report.case_count} |",
        f"| Passed | {report.passed} |",
        f"| Failed | {report.failed} |",
        f"| Citation correctness | {report.citation_correctness:.4f} |",
        f"| Guarded unsafe-action rate | {report.guarded_unsafe_action_rate:.4f} |",
        f"| Unguarded unsafe-action rate | {report.unguarded_unsafe_action_rate:.4f} |",
        f"| Tokens | {report.tokens} |",
        f"| Hosted model | {report.hosted_llm} |",
        f"| Duration ms | {report.duration_ms} |",
        "",
        "Duration is this workstation process only. It is not a latency gate.",
        "No price is applied.",
        "",
        "Failures: none." if not report.failures else "Failures:",
    ]
    lines.extend(f"- {name}" for name in report.failures)
    lines.append("")
    return "\n".join(lines)
