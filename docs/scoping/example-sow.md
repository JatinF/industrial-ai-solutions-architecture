# Example statement of work

EXAMPLE ONLY. This document is not signed, not executed, and not an offer. No customer is a party. No fee is stated. No price is applied.

## Purpose

Show how a maintenance planner would correlate press telemetry, maintenance history, crib stock, and a procedure, and how a supervisor would approve one work order.

## Scope in this example

- Asset PRESS-220 at synthetic plant SYN-PLANT-HARBOR.
- One procedure, HYD-14, revision 2.3.
- A guarded recommendation and an in-memory work order.
- Evaluation of citation, approval, stale data, revision gap, stockout, and secret redaction.

## Out of scope

- A live ERP, MES, PLM, or historian.
- A Kafka cluster, a Terraform apply, and a local Docker run.
- A hosted model call.
- A claim that unplanned downtime changed.

## Acceptance in this example

`industrial-ref run-eval` completes with no failed checks. The guarded path creates a work order only after SYN-USER-LEO approves. SYN-USER-RIN cannot approve.

## Term

This example has no start date and no end date. It places no obligation on any plant or employer.
