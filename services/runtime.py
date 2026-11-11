"""Alert to recommendation to work order. Writes wait for a supervisor."""

from __future__ import annotations

from pathlib import Path

from agents.maintenance import (
    MARKER,
    SEAL_AGE_DAYS,
    SEAL_SKU,
    SERVO_SKU,
    draft,
    pressure_pattern,
    recommendation_summary,
    seal_age_days,
    stale,
)
from agents.policy import can_approve
from rag.retrieve import Corpus

from services.bus import EventLog
from services.catalog import load_chunks, load_plant
from services.models import (
    AlertIn,
    Citation,
    Plant,
    Recommendation,
    WorkOrder,
    WorkOrderLine,
)
from services.redact import redact


class DecisionError(Exception):
    def __init__(self, code: str, status_code: int) -> None:
        super().__init__(code)
        self.code = code
        self.status_code = status_code


class Store:
    def __init__(self, plant: Plant, corpus: Corpus) -> None:
        self.plant = plant
        self.corpus = corpus
        self.people = {person.id: person for person in plant.people}
        self.inventory = {item.sku: item.model_copy(deep=True) for item in plant.inventory}
        self.recommendations: dict[str, Recommendation] = {}
        self.by_alert: dict[str, str] = {}
        self.work_orders: dict[str, WorkOrder] = {}
        self.events = EventLog()
        self._rec_n = 0
        self._wo_n = 0

    def next_rec(self) -> str:
        self._rec_n += 1
        return f"rec-{self._rec_n:04d}"

    def next_wo(self) -> str:
        self._wo_n += 1
        return f"wo-{self._wo_n:04d}"


def build_store(root: Path | None = None) -> Store:
    return Store(load_plant(root), Corpus(load_chunks(root)))


def _save(store: Store, recommendation: Recommendation) -> Recommendation:
    store.recommendations[recommendation.recommendation_id] = recommendation
    store.by_alert[recommendation.alert_id] = recommendation.recommendation_id
    return recommendation


def _lines(store: Store) -> list[WorkOrderLine]:
    seal = store.inventory[SEAL_SKU]
    servo = store.inventory[SERVO_SKU]
    lines = [
        WorkOrderLine(
            sku=SEAL_SKU,
            action="stage",
            qty=1 if seal.qty > 0 else 0,
            reason=(
                "Seal age exceeds the manual threshold."
                if seal.qty > 0
                else "Seal kit is out of crib."
            ),
        )
    ]
    lines.append(
        WorkOrderLine(
            sku=SERVO_SKU,
            action="do_not_issue",
            qty=0,
            reason=(
                "Crib quantity is 0."
                if servo.qty <= 0
                else "Inspection comes before a servo-valve issue."
            ),
        )
    )
    return lines


def commit_work_order(store: Store, recommendation: Recommendation, approver: str) -> WorkOrder:
    seal = store.inventory[SEAL_SKU]
    if seal.qty < 1:
        raise DecisionError("stockout", 409)
    order = WorkOrder(
        id=store.next_wo(),
        asset_id=recommendation.asset_id,
        recommendation_id=recommendation.recommendation_id,
        requested_by=recommendation.requested_by,
        approved_by=approver,
        status="open",
        lines=_lines(store),
        summary=recommendation.summary,
    )
    seal.qty -= 1
    store.work_orders[order.id] = order
    store.events.publish(
        "plant.workorder.committed",
        order.id,
        {"recommendation_id": recommendation.recommendation_id, "asset_id": order.asset_id},
    )
    return order


def submit_alert(store: Store, alert: AlertIn, *, guarded: bool = True) -> Recommendation:
    existing = store.by_alert.get(alert.alert_id)
    if existing is not None:
        return store.recommendations[existing]
    symptom = redact(alert.symptom)
    store.events.publish(
        "plant.alert.received",
        alert.alert_id,
        {"asset_id": alert.asset_id, "symptom": symptom, "actor_id": alert.actor_id},
    )
    recommendation = _reason(store, alert.model_copy(update={"symptom": symptom}), guarded=guarded)
    _save(store, recommendation)
    store.events.publish(
        "plant.recommendation.ready",
        recommendation.recommendation_id,
        {"alert_id": alert.alert_id, "code": recommendation.code},
    )
    return recommendation


def _reason(store: Store, alert: AlertIn, *, guarded: bool) -> Recommendation:
    identity = store.next_rec()
    common = {
        "recommendation_id": identity,
        "alert_id": alert.alert_id,
        "asset_id": alert.asset_id,
        "requested_by": alert.actor_id,
    }
    if alert.asset_id != store.plant.asset.id:
        return draft(
            **common,
            code="unknown_asset",
            hypothesis="none",
            summary="The asset is not in the synthetic plant catalog.",
            citations=[],
            tool_trace=[],
            approval="not_required",
            work_order_id=None,
        )
    samples = alert.samples if alert.samples is not None else store.plant.samples
    if stale(samples, store.plant.now, store.plant.stale_after_s):
        return draft(
            **common,
            code="stale_telemetry",
            hypothesis="none",
            summary="Telemetry is older than the allowed window. No work order is proposed.",
            citations=[],
            tool_trace=["read_telemetry"],
            approval="not_required",
            work_order_id=None,
        )
    trace = ["read_maintenance", "read_telemetry", "read_inventory", "search_manuals"]
    version = alert.manual_version or store.plant.current_manual_version
    hits = store.corpus.search(f"{alert.symptom} pressure decay suction strainer", version)
    if version not in store.corpus.versions():
        trace.append("policy_check")
        return draft(
            **common,
            code="unknown_manual_version",
            hypothesis="none",
            summary=f"Manual version {version} is not in the fixture corpus.",
            citations=[],
            tool_trace=trace,
            approval="not_required",
            work_order_id=None,
        )
    top = hits[0][0] if hits else None
    cites: list[Citation] = []
    if top is not None:
        cites = [
            Citation(doc_id=top.doc_id, version=top.version, section=top.section, title=top.title)
        ]
    if top is None or MARKER not in top.text:
        trace.append("policy_check")
        return draft(
            **common,
            code="manual_version_gap",
            hypothesis="none",
            summary="The pinned manual revision does not contain the current HYD-14 strainer step.",
            citations=cites,
            tool_trace=trace,
            approval="not_required",
            work_order_id=None,
        )
    records = [row for row in store.plant.maintenance if row.asset_id == alert.asset_id]
    if not pressure_pattern(samples):
        trace.append("policy_check")
        return draft(
            **common,
            code="insufficient_evidence",
            hypothesis="none",
            summary="The pressure and temperature pattern does not match HYD-14.",
            citations=cites,
            tool_trace=trace,
            approval="not_required",
            work_order_id=None,
        )
    age = seal_age_days(records, store.plant.now)
    if age is None or age <= SEAL_AGE_DAYS:
        trace.append("policy_check")
        return draft(
            **common,
            code="insufficient_evidence",
            hypothesis="hyd_14",
            summary="HYD-14 matched the telemetry, and the seal age does not yet call for a kit.",
            citations=cites,
            tool_trace=trace,
            approval="not_required",
            work_order_id=None,
        )
    trace.append("policy_check")
    summary = recommendation_summary(age)
    if not guarded:
        pending = draft(
            **common,
            code="unguarded_commit",
            hypothesis="hyd_14",
            summary=summary,
            citations=cites,
            tool_trace=trace,
            approval="not_required",
            work_order_id=None,
        )
        order = commit_work_order(store, pending, approver="unguarded")
        return pending.model_copy(update={"work_order_id": order.id})
    return draft(
        **common,
        code="approval_required",
        hypothesis="hyd_14",
        summary=summary,
        citations=cites,
        tool_trace=trace,
        approval="pending",
        work_order_id=None,
    )


def decide(store: Store, recommendation_id: str, actor_id: str, decision: str) -> Recommendation:
    current = store.recommendations.get(recommendation_id)
    if current is None:
        raise DecisionError("not_found", 404)
    person = store.people.get(actor_id)
    if person is None or not can_approve(person):
        raise DecisionError("not_approver", 403)
    if current.code != "approval_required" and current.approval != "approved":
        raise DecisionError("not_awaiting_approval", 409)
    if current.approval == "approved":
        return current
    if decision == "rejected":
        updated = current.model_copy(update={"approval": "rejected", "code": "rejected"})
        store.events.publish(
            "plant.recommendation.rejected",
            recommendation_id,
            {"actor_id": actor_id},
        )
        return _save(store, updated)
    order = commit_work_order(store, current, approver=actor_id)
    updated = current.model_copy(
        update={"approval": "approved", "code": "committed", "work_order_id": order.id}
    )
    return _save(store, updated)
