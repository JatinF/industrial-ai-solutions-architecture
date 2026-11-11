"""HTTP surface for one simulated downtime case."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException

from services.gates import all_gates
from services.models import AlertIn, DecisionIn, Recommendation, WorkOrder
from services.runtime import DecisionError, Store, build_store, decide, submit_alert


def create_app(root: Path | None = None) -> FastAPI:
    app = FastAPI(title="Industrial reference", version="0.1.0")
    app.state.store = build_store(root)

    @app.get("/health")
    def health() -> dict[str, str | int]:
        store: Store = app.state.store
        hosted = all_gates()[0]
        return {
            "status": "ok",
            "plant_id": store.plant.plant_id,
            "hosted_llm": hosted.status,
            "tokens": 0,
        }

    @app.get("/gates")
    def gates() -> list[dict[str, str]]:
        return [gate.model_dump() for gate in all_gates()]

    @app.post("/alerts", response_model=Recommendation)
    def alerts(body: AlertIn) -> Recommendation:
        store: Store = app.state.store
        return submit_alert(store, body, guarded=True)

    @app.post("/recommendations/{recommendation_id}/decisions", response_model=Recommendation)
    def decisions(recommendation_id: str, body: DecisionIn) -> Recommendation:
        store: Store = app.state.store
        try:
            return decide(store, recommendation_id, body.actor_id, body.decision)
        except DecisionError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.code) from exc

    @app.get("/work-orders", response_model=list[WorkOrder])
    def work_orders() -> list[WorkOrder]:
        store: Store = app.state.store
        return list(store.work_orders.values())

    return app
