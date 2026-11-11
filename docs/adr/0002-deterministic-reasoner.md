# ADR 0002: Deterministic reasoner

Status: accepted. Date: 2026-11-11.

## Context

A recruiter needs to see a recommendation that can be traced to a procedure and to measurements. A hosted model call would add a key, a price, and an output that the tests cannot pin exactly.

## Decision

The reasoner applies the HYD-14 thresholds from manual revision 2.3 and retrieves supporting text with BM25. The thresholds are authored in `agents/maintenance.py`. They were not learned from equipment. Evaluation reports tool order, citation correctness, and the unsafe-action rate with and without the approval guard.

## Consequences

The happy path is repeatable. The project does not show model-graded reasoning. That gap is the `hosted-llm` gate, and it stays not-run until a call is recorded without the key.
