# Stakeholder map

Synthetic plant SYN-PLANT-HARBOR. These people are fixtures. They are not a customer team and they did not attend a workshop.

| Id | Role | Group | Can request | Can approve a write |
| --- | --- | --- | --- | --- |
| SYN-USER-MAYA | Maintenance planner | SYN-SG-PLANNER | Yes | No |
| SYN-USER-LEO | Shift supervisor | SYN-SG-SUPERVISOR | Yes | Yes |
| SYN-USER-RIN | Technician | SYN-SG-TECHNICIAN | Yes | No |

## Systems in the story

| System | What this reference uses | Live call |
| --- | --- | --- |
| ERP | Crib quantities for SEAL-KIT-220 and SERVO-VALVE-14 | not-run |
| MES | Maintenance history and the work-order record | not-run |
| PLM | Manual revisions 2.2 and 2.3 | not-run |
| IoT | Three hydraulic samples on PRESS-220 | not-run |

## Decision rights

The planner can ask for a recommendation. The supervisor is the only role that can commit a work order. The technician can see the recommendation and cannot approve it. A rejected recommendation writes no work order.

No external user, installer, or plant employee is represented here.
