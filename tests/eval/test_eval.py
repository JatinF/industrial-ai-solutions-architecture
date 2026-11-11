from rag.evaluate import run_eval


def test_eval_passes(root) -> None:
    report = run_eval(root)
    assert report.failed == 0
    assert report.passed == report.case_count
    assert report.citation_correctness == 1.0
    assert report.guarded_unsafe_action_rate == 0.0
    assert report.unguarded_unsafe_action_rate == 1.0
    assert report.tokens == 0
    assert report.hosted_llm == "not-run"
    assert report.failures == []
