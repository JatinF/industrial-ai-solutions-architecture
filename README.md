# Industrial AI solutions architecture

Self-directed reference for one simulated downtime workflow. A planner correlates maintenance history, press telemetry, crib stock, and a procedure. A supervisor approves. Then one work order is written.

This is not a customer deployment, not a record of professional manufacturing work, and not evidence that any plant used it. The plant id is SYN-PLANT-HARBOR.

![One downtime workflow: plant sources, event log, maintenance reasoner, manual retriever and approval policy, supervisor approval, and one work order.](docs/diagrams/sketch-architecture.svg)

![How the reasoner builds a part plan: four tools, a hypothesis rule, supervisor approval, then a stock-checked commit.](docs/diagrams/sketch-reasoning.svg)

`industrial-ref run-scenario` runs that path on fixtures. Before approval the code is `approval_required` and no work order exists. After SYN-USER-LEO approves, one order is committed. SERVO-VALVE-14 is not issued. Tokens are 0. No price is applied. No model is called.

## What the scenario uses

| Source | Fixture | Live system |
| --- | --- | --- |
| ERP crib | SEAL-KIT-220 quantity 2, SERVO-VALVE-14 quantity 0 | not-run |
| MES history | Seal replaced 2025-09-02, filter PM overdue | not-run |
| PLM manual | SYN-MAN-HYD-220 revision 2.3, section HYD-14 | not-run |
| IoT | Three PRESS-220 samples on 2026-11-11 | not-run |

The reasoner is deterministic. Thresholds come from the synthetic manual: three readings under 140 bar, oil temperature above 65 C, seal age over 300 days. Retrieval is BM25. A hosted call to `grok-4.7` at `https://api.x.ai/v1` is implemented only as a refusal. If `XAI_API_KEY` is set, the gate is blocked and the key is not sent.

## Measured evaluation

Workstation run of `industrial-ref run-eval`. The committed copy is `reports/eval_results.md`. Duration is this process only. It is not a latency gate and it is not copied from another repository.

| Field | Value |
| --- | --- |
| Cases | 18 |
| Passed | 18 |
| Failed | 0 |
| Citation correctness | 1.0000 |
| Guarded unsafe-action rate | 0.0000 |
| Unguarded unsafe-action rate | 1.0000 |
| Tokens | 0 |
| Hosted model | not-run |
| Eval duration | 18.3172 ms on this workstation for the committed report. Not a regression gate. |

The unguarded rate is one contrast case that commits without approval. That path is not on the API. Pytest on this machine: 20 passed, branch coverage 88.92%. Ruff and mypy strict were clean. A local Docker build was not run.

## Gates

| Gate | Status |
| --- | --- |
| Hosted model | not-run, or blocked when a key is present. The key is not sent. |
| Kafka broker | not-run. The log is in-process. |
| Terraform apply | not-run |
| Local Docker build | not-run. Docker is not installed on this workstation. |
| Live ERP, MES, PLM, IoT | not-run |
| Customer deployment | not-run |

GitHub Actions `docker-build` is the image evidence when that job is green. It is not a local `docker build`.

## Package

| Path | Contents |
| --- | --- |
| `docs/discovery/` | Workshop questions, stakeholder map, requirements |
| `docs/architecture/` | C4 diagrams and contracts |
| `docs/adr/` | Simulated boundary, deterministic reasoner, approval before commit |
| `docs/scoping/` | Planning estimate, milestones, RAID, example SOW |
| `services/` | Fixtures, event log, FastAPI |
| `agents/` | Reasoner and approval policy |
| `rag/` | Manual index, BM25, evaluation |
| `infra/terraform/` | Unapplied plant-id output |
| `tests/` | Unit, lifecycle, and evaluation |

## Commands

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ruff check services agents rag tests scripts
.\.venv\Scripts\python.exe -m mypy services agents rag
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m services.cli run-scenario
.\.venv\Scripts\python.exe -m services.cli run-eval
```

`GET /health` and `GET /gates` report the boundary. `POST /alerts` creates a recommendation. `POST /recommendations/{id}/decisions` approves or rejects it. Nothing in those routes calls Workday, an ERP, or a model.

## License

MIT, 2026, Jatinder Singh.
