# Workshop questionnaire

Engagement SYN-ENGAGE-DOWNTIME-001. Plant SYN-PLANT-HARBOR. These questions are the discovery script for this reference. They were not asked of a customer.

## Reliability

1. Which asset causes the most unplanned stops in the last 90 days, and how is a stop counted?
2. What is the current mean time between stops for that asset, and who owns the number?
3. Which telemetry points are trusted: historian tag, PLC address, sample rate, and the clock source?
4. How old can a sample be before a recommendation must stop?
5. Which fault codes already have a written procedure, and which revision is current?

## Maintenance and materials

6. Where is the maintenance history stored, and what identifies a closed job?
7. Which job changed the part we expect to stage, and on what date?
8. What crib quantity blocks an issue transaction?
9. Who is allowed to approve a work order, and who is explicitly not allowed?
10. What must never happen automatically: start the asset, issue a zero-quantity part, or skip the procedure revision?

## Documents

11. Which manual is the system of record, and how is a revision retired?
12. What citation is acceptable: document id, revision, and section, or a page image?
13. Who updates the manual after a procedure change, and how long may two revisions overlap?

## Operations

14. Who receives the recommendation on shift, and what do they do if they reject it?
15. What evidence must be kept when a recommendation is approved: actor, time, revision, and parts staged?
16. Which systems are out of scope for a first slice: purchasing, payroll, and production scheduling?

## Done when

A recommendation for the chosen asset cites one current procedure section, refuses stale telemetry, and does not write a work order until the named approver accepts it.
