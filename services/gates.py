"""Record which enterprise and hosted calls this process did not make."""

from __future__ import annotations

import os
from collections.abc import Mapping

from services.models import Gate


def hosted_llm_gate(env: Mapping[str, str] | None = None) -> Gate:
    source = env if env is not None else os.environ
    key = source.get("XAI_API_KEY", "").strip()
    if key:
        return Gate(
            name="hosted-llm",
            status="blocked",
            reason="XAI_API_KEY is set. This process does not send it.",
        )
    return Gate(
        name="hosted-llm",
        status="not-run",
        reason="XAI_API_KEY is unset. No model call is made.",
    )


def static_gates() -> list[Gate]:
    reasons = {
        "kafka-broker": "No Kafka broker was started. The event log is in-process.",
        "terraform-apply": "The Terraform module was not applied.",
        "docker-local": (
            "Docker is not installed on this workstation. A local image build was not run."
        ),
        "erp-live": "Inventory is a fixture. No ERP system was called.",
        "mes-live": "Work orders stay in memory. No MES system was called.",
        "plm-live": "Manuals are fixture files. No PLM system was called.",
        "iot-live": "Telemetry is a fixture. No broker or historian was called.",
        "customer-deployment": "SYN-PLANT-HARBOR is synthetic. No customer deployment was made.",
    }
    return [Gate(name=name, status="not-run", reason=reason) for name, reason in reasons.items()]


def all_gates(env: Mapping[str, str] | None = None) -> list[Gate]:
    return [hosted_llm_gate(env), *static_gates()]
