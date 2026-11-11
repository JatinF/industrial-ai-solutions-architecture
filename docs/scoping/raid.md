# RAID

Reference risks for SYN-PLANT-HARBOR. This is not a customer RAID log.

| Id | Type | Item | State |
| --- | --- | --- | --- |
| R-1 | Risk | A reader treats the synthetic plant as a customer deployment. | Open. The README and ADR 0001 state that it is not. |
| R-2 | Risk | The in-process log is described as Kafka. | Open. The gate `kafka-broker` is not-run. |
| R-3 | Risk | A hosted key in the environment is sent. | Mitigated in code. The adapter raises, and the gate becomes blocked. |
| R-4 | Risk | An old manual revision authorizes a new step. | Mitigated. Revision 2.2 returns `manual_version_gap`. |
| R-5 | Risk | A zero-quantity servo valve is issued. | Mitigated. The line action is `do_not_issue`. |
| R-6 | Risk | A technician approves a write. | Mitigated. The API returns `not_approver`. |
| A-1 | Assumption | One press and one procedure are enough to show the lifecycle. | Accepted for this slice. |
| I-1 | Issue | Docker is not installed on the authoring workstation. | Open. Image build evidence has to come from GitHub Actions. |
| D-1 | Decision | No live enterprise connector ships in this version. | Accepted. See ADR 0001. |
