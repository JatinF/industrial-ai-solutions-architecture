from datetime import timedelta

from services.models import AlertIn, Sample
from services.runtime import DecisionError, build_store, decide, submit_alert


def test_unknown_manual_and_calm_telemetry() -> None:
    store = build_store()
    missing = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-VER",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
            manual_version="9.9",
        ),
    )
    assert missing.code == "unknown_manual_version"
    now = store.plant.now
    calm = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-CALM",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
            samples=[
                Sample(ts=now - timedelta(minutes=15), pressure_bar=180, oil_temp_c=40),
                Sample(ts=now - timedelta(minutes=10), pressure_bar=178, oil_temp_c=41),
                Sample(ts=now - timedelta(minutes=5), pressure_bar=176, oil_temp_c=42),
            ],
        ),
    )
    assert calm.code == "insufficient_evidence"
    assert calm.work_order_id is None


def test_recent_seal_does_not_stage_a_kit() -> None:
    store = build_store()
    seal = store.plant.maintenance[0].model_copy(update={"closed_on": store.plant.now})
    store.plant.maintenance[0] = seal
    result = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-NEWSEAL",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
        ),
    )
    assert result.code == "insufficient_evidence"
    assert result.hypothesis == "hyd_14"


def test_stockout_does_not_commit() -> None:
    store = build_store()
    store.inventory["SEAL-KIT-220"].qty = 0
    ready = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-STOCK",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
        ),
    )
    assert ready.code == "approval_required"
    try:
        decide(store, ready.recommendation_id, "SYN-USER-LEO", "approved")
    except DecisionError as exc:
        assert exc.code == "stockout"
    else:
        raise AssertionError("stockout must not commit")
    assert store.work_orders == {}


def test_manual_miss_and_missing_seal_record() -> None:
    store = build_store()
    missed = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-NOHITS",
            asset_id="PRESS-220",
            symptom="zzzzqqq",
            actor_id="SYN-USER-MAYA",
            manual_version="0.1",
        ),
    )
    assert missed.code == "manual_version_gap"
    assert missed.citations == []
    store.plant.maintenance.clear()
    no_seal = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-NOSEAL",
            asset_id="PRESS-220",
            symptom="pressure decay suction strainer",
            actor_id="SYN-USER-MAYA",
        ),
    )
    assert no_seal.code == "insufficient_evidence"
    assert no_seal.hypothesis == "hyd_14"


def test_decision_errors() -> None:
    store = build_store()
    try:
        decide(store, "rec-missing", "SYN-USER-LEO", "approved")
    except DecisionError as exc:
        assert exc.code == "not_found"
        assert exc.status_code == 404
    else:
        raise AssertionError("missing recommendation")
    stale = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-OLDTEL",
            asset_id="PRESS-220",
            symptom="pressure decay",
            actor_id="SYN-USER-MAYA",
            samples=[],
        ),
    )
    assert stale.code == "stale_telemetry"
    try:
        decide(store, stale.recommendation_id, "SYN-USER-LEO", "approved")
    except DecisionError as exc:
        assert exc.code == "not_awaiting_approval"
    else:
        raise AssertionError("stale recommendation is not approvable")
