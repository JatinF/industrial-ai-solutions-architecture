# ADR 0001: Simulated enterprise boundary

Status: accepted. Date: 2026-11-11.

## Context

The reference has to show an industrial workflow: maintenance history, telemetry, crib stock, and a procedure, ending in a work order. No plant, ERP, MES, PLM, or historian was available to this repository.

## Decision

SYN-PLANT-HARBOR is synthetic. Connectors read fixtures. The event log is in-process. Terraform is not applied. Docker is not run locally. Live gates stay `not-run`.

A hosted model adapter exists for `grok-4.7` at `https://api.x.ai/v1`. The running path does not call it. If `XAI_API_KEY` is set, the gate is `blocked` and the key is not sent. Tokens are 0. No price is applied.

## Consequences

The repository can demonstrate the lifecycle and the failure order. It cannot demonstrate downtime reduction, a customer deployment, or a broker. Those claims stay out of the README.
