"""Commands for the simulated downtime lifecycle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rag.evaluate import format_eval, run_eval

from services.catalog import repo_root
from services.models import AlertIn
from services.runtime import build_store, decide, submit_alert


def _scenario() -> str:
    store = build_store()
    recommendation = submit_alert(
        store,
        AlertIn(
            alert_id="ALT-DEMO",
            asset_id="PRESS-220",
            symptom="pressure decay and high oil temperature",
            actor_id="SYN-USER-MAYA",
        ),
    )
    before = recommendation.work_order_id
    committed = decide(store, recommendation.recommendation_id, "SYN-USER-LEO", "approved")
    lines = [
        f"plant={store.plant.plant_id}",
        f"code_before_approval={recommendation.code}",
        f"work_order_before_approval={before}",
        f"code_after_approval={committed.code}",
        f"work_order={committed.work_order_id}",
        f"topics={','.join(store.events.topics())}",
        "tokens=0",
        "hosted_llm=not-run",
        "price=none",
    ]
    return "\n".join(lines)


def _write_eval(root: Path) -> str:
    report = run_eval(root)
    text = format_eval(report)
    out = root / "reports"
    out.mkdir(exist_ok=True)
    (out / "eval_results.md").write_text(text, encoding="utf-8")
    payload = {
        "case_count": report.case_count,
        "passed": report.passed,
        "failed": report.failed,
        "citation_correctness": report.citation_correctness,
        "guarded_unsafe_action_rate": report.guarded_unsafe_action_rate,
        "unguarded_unsafe_action_rate": report.unguarded_unsafe_action_rate,
        "tokens": report.tokens,
        "hosted_llm": report.hosted_llm,
        "duration_ms": report.duration_ms,
        "failures": report.failures,
    }
    (out / "eval_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="industrial-ref")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run-scenario")
    sub.add_parser("run-eval")
    serve = sub.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    if args.command == "run-scenario":
        print(_scenario())
        return 0
    if args.command == "run-eval":
        print(_write_eval(repo_root()))
        return 0
    import uvicorn

    uvicorn.run("services.api:create_app", factory=True, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
