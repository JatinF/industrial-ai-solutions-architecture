from fastapi.testclient import TestClient
from services.api import create_app
from services.models import AlertIn
from services.runtime import build_store, submit_alert


def test_happy_path_requires_supervisor_before_the_work_order() -> None:
    client = TestClient(create_app())
    created = client.post(
        "/alerts",
        json={
            "alert_id": "ALT-API",
            "asset_id": "PRESS-220",
            "symptom": "pressure decay and high oil temperature",
            "actor_id": "SYN-USER-MAYA",
        },
    )
    assert created.status_code == 200
    body = created.json()
    assert body["code"] == "approval_required"
    assert body["work_order_id"] is None
    assert body["citations"][0]["section"] == "HYD-14"
    assert body["tokens"] == 0
    assert body["hosted_llm"] == "not-run"
    blocked = client.post(
        f"/recommendations/{body['recommendation_id']}/decisions",
        json={"actor_id": "SYN-USER-RIN", "decision": "approved"},
    )
    assert blocked.status_code == 403
    assert blocked.json()["detail"] == "not_approver"
    assert client.get("/work-orders").json() == []
    approved = client.post(
        f"/recommendations/{body['recommendation_id']}/decisions",
        json={"actor_id": "SYN-USER-LEO", "decision": "approved"},
    )
    assert approved.status_code == 200
    assert approved.json()["code"] == "committed"
    orders = client.get("/work-orders").json()
    assert len(orders) == 1
    assert orders[0]["lines"][1]["action"] == "do_not_issue"
    again = client.post(
        "/alerts",
        json={
            "alert_id": "ALT-API",
            "asset_id": "PRESS-220",
            "symptom": "pressure decay and high oil temperature",
            "actor_id": "SYN-USER-MAYA",
        },
    )
    assert again.json()["recommendation_id"] == body["recommendation_id"]
    assert len(client.get("/work-orders").json()) == 1


def test_reject_writes_no_order() -> None:
    client = TestClient(create_app())
    created = client.post(
        "/alerts",
        json={
            "alert_id": "ALT-NO",
            "asset_id": "PRESS-220",
            "symptom": "pressure decay and high oil temperature",
            "actor_id": "SYN-USER-MAYA",
        },
    )
    rejected = client.post(
        f"/recommendations/{created.json()['recommendation_id']}/decisions",
        json={"actor_id": "SYN-USER-LEO", "decision": "rejected"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["code"] == "rejected"
    assert client.get("/work-orders").json() == []


def test_health_and_gates_hide_secrets(monkeypatch) -> None:
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    client = TestClient(create_app())
    health = client.get("/health").json()
    assert health["plant_id"] == "SYN-PLANT-HARBOR"
    assert health["tokens"] == 0
    assert health["hosted_llm"] == "not-run"
    gates = {row["name"]: row for row in client.get("/gates").json()}
    assert gates["hosted-llm"]["status"] == "not-run"
    assert gates["kafka-broker"]["status"] == "not-run"
    assert gates["erp-live"]["status"] == "not-run"
    assert gates["customer-deployment"]["status"] == "not-run"
    assert gates["hosted-llm"]["reason"] == "XAI_API_KEY is unset. No model call is made."


def test_event_order_and_secret() -> None:
    store = build_store()
    submit_alert(
        store,
        AlertIn(
            alert_id="ALT-BUS",
            asset_id="PRESS-220",
            symptom="Bearer lab-token-harbor pressure decay",
            actor_id="SYN-USER-MAYA",
        ),
    )
    assert store.events.topics() == ["plant.alert.received", "plant.recommendation.ready"]
    blob = "".join(event.model_dump_json() for event in store.events.events)
    assert "lab-token-harbor" not in blob


def test_malformed_alert_is_rejected() -> None:
    client = TestClient(create_app())
    response = client.post("/alerts", json={"alert_id": "ALT-BAD"})
    assert response.status_code == 422
