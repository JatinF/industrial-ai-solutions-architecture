"""Contracts for the simulated plant. Extra fields are rejected."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Sample(Strict):
    ts: datetime
    pressure_bar: float
    oil_temp_c: float


class Person(Strict):
    id: str
    role: str
    groups: list[str]


class MaintenanceRecord(Strict):
    id: str
    asset_id: str
    closed_on: datetime | None = None
    status: str
    summary: str
    component: str


class InventoryPosition(Strict):
    sku: str
    description: str
    qty: int
    location: str
    lead_days: int = 0


class Asset(Strict):
    id: str
    name: str
    line: str


class Plant(Strict):
    plant_id: str
    engagement_id: str
    now: datetime
    stale_after_s: int
    current_manual_version: str
    asset: Asset
    people: list[Person]
    maintenance: list[MaintenanceRecord]
    inventory: list[InventoryPosition]
    samples: list[Sample]


class Chunk(Strict):
    doc_id: str
    version: str
    asset_id: str
    section: str
    title: str
    text: str


class Citation(Strict):
    doc_id: str
    version: str
    section: str
    title: str


class WorkOrderLine(Strict):
    sku: str
    action: Literal["stage", "do_not_issue"]
    qty: int
    reason: str


class WorkOrder(Strict):
    id: str
    asset_id: str
    recommendation_id: str
    requested_by: str
    approved_by: str
    status: Literal["open"]
    lines: list[WorkOrderLine]
    summary: str


class Recommendation(Strict):
    recommendation_id: str
    alert_id: str
    asset_id: str
    requested_by: str
    code: str
    hypothesis: str
    summary: str
    citations: list[Citation]
    tool_trace: list[str]
    approval: Literal["pending", "approved", "rejected", "not_required"]
    work_order_id: str | None
    tokens: int = 0
    hosted_llm: Literal["not-run"] = "not-run"


class AlertIn(Strict):
    alert_id: str
    asset_id: str
    symptom: str
    actor_id: str
    manual_version: str | None = None
    samples: list[Sample] | None = None


class DecisionIn(Strict):
    actor_id: str
    decision: Literal["approved", "rejected"]


class Gate(Strict):
    name: str
    status: Literal["not-run", "blocked"]
    reason: str


class Event(Strict):
    topic: str
    key: str
    payload: dict[str, str]
