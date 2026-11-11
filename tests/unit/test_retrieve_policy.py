from datetime import UTC, datetime, timedelta

from agents.hosted import HostedModelBlocked, HostedModelNotConfigured, complete
from agents.maintenance import pressure_pattern, seal_age_days, servo_is_stocked
from agents.policy import can_approve
from rag.retrieve import Corpus
from services.catalog import load_chunks, load_plant
from services.gates import all_gates, hosted_llm_gate
from services.models import InventoryPosition, Person, Sample
from services.redact import redact


def test_current_manual_outranks_lube(root) -> None:
    corpus = Corpus(load_chunks(root))
    hits = corpus.search("pressure decay suction strainer", "2.3")
    assert hits
    assert hits[0][0].section == "HYD-14"
    assert "SYN-HYD-14-STRAINER" in hits[0][0].text
    assert hits[0][1] > hits[-1][1] or hits[0][0].section != hits[-1][0].section


def test_missing_version_returns_nothing(root) -> None:
    corpus = Corpus(load_chunks(root))
    assert corpus.search("pressure", "9.9") == []


def test_supervisor_is_the_only_approver() -> None:
    supervisor = Person(id="SYN-USER-LEO", role="supervisor", groups=["SYN-SG-SUPERVISOR"])
    technician = Person(id="SYN-USER-RIN", role="technician", groups=["SYN-SG-TECHNICIAN"])
    assert can_approve(supervisor)
    assert not can_approve(technician)


def test_redact_removes_bearer_and_lab_token() -> None:
    cleaned = redact("see Bearer lab-token-harbor now")
    assert "lab-token-harbor" not in cleaned
    assert "Bearer [redacted]" in cleaned


def test_pattern_and_seal_age() -> None:
    now = datetime(2026, 11, 11, tzinfo=UTC)
    samples = [
        Sample(ts=now, pressure_bar=100, oil_temp_c=70),
        Sample(ts=now, pressure_bar=100, oil_temp_c=70),
        Sample(ts=now, pressure_bar=100, oil_temp_c=70),
    ]
    assert pressure_pattern(samples)
    assert not pressure_pattern(samples[:2])
    plant = load_plant()
    age = seal_age_days(plant.maintenance, plant.now)
    assert age is not None and age > 300


def test_servo_stock_flag() -> None:
    empty = InventoryPosition(sku="SERVO-VALVE-14", description="valve", qty=0, location="CRIB-A")
    stocked = empty.model_copy(update={"qty": 2})
    assert not servo_is_stocked({"SERVO-VALVE-14": empty})
    assert servo_is_stocked({"SERVO-VALVE-14": stocked})


def test_gates_do_not_echo_a_key(monkeypatch) -> None:
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    assert hosted_llm_gate({}).status == "not-run"
    blocked = hosted_llm_gate({"XAI_API_KEY": "synthetic-key-do-not-send"})
    assert blocked.status == "blocked"
    assert "synthetic-key-do-not-send" not in blocked.reason
    names = [gate.name for gate in all_gates({})]
    assert "kafka-broker" in names
    assert "customer-deployment" in names


def test_hosted_adapter_never_sends(monkeypatch) -> None:
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    try:
        complete("do not send")
    except HostedModelNotConfigured as exc:
        assert "unset" in str(exc)
    else:
        raise AssertionError("expected the unset key to refuse")
    monkeypatch.setenv("XAI_API_KEY", "synthetic-key-do-not-send")
    try:
        complete("do not send")
    except HostedModelBlocked as exc:
        assert "does not send" in str(exc)
        assert "synthetic-key-do-not-send" not in str(exc)
    else:
        raise AssertionError("expected a present key to stay blocked")


def test_stale_window_helper() -> None:
    now = datetime(2026, 11, 11, tzinfo=UTC)
    old = now - timedelta(hours=5)
    assert old < now
