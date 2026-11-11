# ADR 0003: Approval before commit

Status: accepted. Date: 2026-11-11.

## Context

Creating a work order and staging a part are writes. The discovery script says a technician must not approve them, and a zero crib quantity must not become an issue.

## Decision

The API always runs guarded. `approval_required` stores no work order. `SYN-SG-SUPERVISOR` may approve or reject. Approval stages one SEAL-KIT-220 and records SERVO-VALVE-14 as `do_not_issue`. A second approval returns the same order. Rejection writes nothing.

The evaluation also runs one unguarded commit so the report can show the unsafe-action rate without the guard. That path is not exposed on the API.

## Consequences

The guarded unsafe-action rate on the write case is the measured evidence for this control. A plant policy engine was not configured.
