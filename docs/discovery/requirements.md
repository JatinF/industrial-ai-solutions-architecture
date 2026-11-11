# Requirements

Source: the workshop questions in this folder. Scope is one asset, PRESS-220, on line LINE-PRESS-01. Status is what this repository implements against fixtures.

| Id | Requirement | Status | Test |
| --- | --- | --- | --- |
| REQ-001 | Correlate maintenance history, telemetry, crib quantity, and the current manual before recommending work. | Implemented on fixtures | `happy-trace` |
| REQ-002 | Cite document id, revision, and section. | Implemented | `happy-citation` |
| REQ-003 | A write waits for SYN-SG-SUPERVISOR. | Implemented | API lifecycle test |
| REQ-004 | A zero crib quantity is not an issue transaction. | Implemented | `approve-no-servo` |
| REQ-005 | Telemetry older than one hour stops the recommendation. | Implemented | `stale` |
| REQ-006 | A retired manual revision cannot authorize the current strainer step. | Implemented | `old-manual` |
| REQ-007 | Repeating an alert id does not create a second work order. | Implemented | `alert-replay` |
| REQ-008 | Bearer values and `lab-token-` strings are removed before storage. | Implemented | `secret-redacted` |
| REQ-009 | The hosted model is not called. | Implemented | gate `hosted-llm` |
| REQ-010 | Live ERP, MES, PLM, and IoT calls stay not-run until a real system and a recorded result exist. | Documented, not run | gates |

Out of scope for this slice: purchasing, a live broker, a multi-site rollout, and any claim of reduced downtime in a plant.
