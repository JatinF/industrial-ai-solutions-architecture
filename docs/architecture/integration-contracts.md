# Integration contracts

These are the payloads the in-process log and the HTTP API actually use. They are not vendor interface agreements.

## Alert

`POST /alerts`

| Field | Rule |
| --- | --- |
| alert_id | Idempotency key. A repeat returns the same recommendation. |
| asset_id | Must be PRESS-220 for this plant. |
| symptom | Free text. Bearer values and `lab-token-` strings are redacted before storage. |
| actor_id | Recorded as the requester. |
| manual_version | Optional. Default is 2.3. |
| samples | Optional. Default is the fixture window. |

## Topics

| Topic | When | Key |
| --- | --- | --- |
| plant.alert.received | Alert accepted | alert_id |
| plant.recommendation.ready | Reasoner finished | recommendation_id |
| plant.workorder.committed | Supervisor approved and the order was written | work_order id |
| plant.recommendation.rejected | Supervisor rejected | recommendation_id |

Payload values are strings. Secrets are redacted before `publish`.

## Work order

A committed order has status `open`. Lines:

| SKU | Action in the happy path | Quantity |
| --- | --- | --- |
| SEAL-KIT-220 | stage | 1, and the crib count drops by 1 |
| SERVO-VALVE-14 | do_not_issue | 0 |

Approval is `POST /recommendations/{id}/decisions` with `decision` of `approved` or `rejected`. The actor must be in `SYN-SG-SUPERVISOR`.

## Manual citation

A citation has `doc_id`, `version`, `section`, and `title`. The current procedure is `SYN-MAN-HYD-220`, version `2.3`, section `HYD-14`.

## Replacement rule

A live ERP, MES, PLM, or IoT adapter can replace a fixture only when a call is recorded without secrets and the matching gate moves off `not-run`. Until then the fixture remains the system under test.
