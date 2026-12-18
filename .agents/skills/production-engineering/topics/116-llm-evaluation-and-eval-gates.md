---
topic: 116
title: LLM Evaluation & Eval Gates
category: K
skill: production-engineering
status: stable
---

# 116 — LLM Evaluation & Eval Gates

## 1. Topic name and metadata

- **Number:** 116 of 121
- **Title:** LLM Evaluation & Eval Gates
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/116-llm-evaluation-and-eval-gates.md`

## 2. What it is

LLM evaluation measures a system against representative tasks, safety constraints, cost, and latency; an eval gate blocks or conditions a release when required metrics regress.

## 3. Why it exists

Traditional unit tests cannot fully describe open-ended language behavior. Prompt, model, retrieval, and tool changes can improve one slice while harming another, so releases need repeatable evidence.

## 4. The engineering problem it solves

Teams need to distinguish real quality changes from sampling noise, avoid shipping unsafe behavior, and connect offline scores to production outcomes. Evaluation is a measurement system, not a single magic score.

## 5. How it works internally

A dataset contains inputs, expected properties, labels, or reference answers. A runner invokes the complete system under test, captures output and telemetry, and applies deterministic checks, rubric-based review, or a judge model. Aggregation reports quality by slice with confidence intervals and compares against a baseline.

## 6. Architecture and design principles

Version datasets, prompts, models, retrieval indexes, tool policies, and evaluator code. Keep test data representative and privacy-safe. Prefer deterministic assertions for structure and safety, use human review for ambiguous quality, and treat judge-model scores as noisy measurements requiring calibration.

## 7. When to use it

Use evals before changing prompts, models, retrieval, guardrails, tools, or token budgets; use online monitoring after release to detect distribution shift.

## 8. When NOT to use it

Do not gate a release on a tiny hand-picked set or a single aggregate score. Do not replace security review or authorization tests with a judge model.

**Alternatives:** deterministic contract tests, human acceptance review, canary traffic, and domain-specific integration tests.

## 9. Implementation strategies

Separate gates into correctness, safety, retrieval, cost, and latency. Store raw cases and metadata, but redact sensitive fields. Use fixed seeds where supported, multiple samples for stochastic tasks, and confidence-aware thresholds.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class EvalResult:
    passed: bool
    metric: str
    value: float
    threshold: float

def gate(result: EvalResult) -> None:
    if not result.passed or result.value < result.threshold:
        raise RuntimeError(f"evaluation gate failed: {result.metric}")
```

## 10. Production-grade implementation

**Scenario:** a support assistant changes model and retrieval index. The release must preserve citation correctness, refusal behavior, and p95 latency.

Run the candidate against a frozen regression set, adversarial safety set, and fresh examples stratified by language, product, and difficulty. Compare to the last production baseline, require no critical safety regression, and allow quality thresholds to vary by slice. Publish a report with commit IDs, configuration, sample size, and failures.

Use shadow production traffic only with privacy controls and no side effects. Canary after offline gates pass, then monitor online indicators. Roll back the model or prompt alias when a critical slice regresses.

## 11. Code examples (inline in section 9)

The gate function shows fail-closed release behavior. A real gate should report all failed metrics, preserve the artifact, and distinguish an unavailable evaluator from a passing result.

## 12. FastAPI integration where relevant

Expose an internal evaluation endpoint only in controlled environments. Keep production request handlers free of judge calls; online sampling should be asynchronous and bounded. Return request and model versions in response metadata for trace correlation.

## 13. Distributed-system considerations

Evaluation runners need queue backpressure, retry-safe case IDs, and isolated rate limits. Store results idempotently by dataset, case, configuration, and repetition. A partial run is not a pass; the gate must know whether all required cases completed.

## 14. AI/ML/LLM application examples where relevant

For RAG, evaluate retrieval recall, citation support, answer faithfulness, and abstention on missing evidence separately. For agents, evaluate tool selection, argument validity, budget compliance, and termination rather than only final prose.

## 15. Security considerations

Keep secrets and private user content out of shared datasets. Treat evaluator prompts and judge outputs as untrusted. Prevent test fixtures from triggering real tools, sending messages, or writing production data.

## 16. Performance considerations

Evaluation can multiply model spend. Cache immutable case results, batch compatible requests, sample large datasets, and reserve full runs for release candidates. Track evaluator cost and duration as first-class gate metadata.

## 17. Common mistakes

Leaking reference answers into prompts; tuning to a public benchmark; hiding failures under an aggregate average; changing dataset and model together without versioning; and calling a judge score “ground truth.”

## 18. Anti-patterns

A gate that can be bypassed with a manual approval and leaves no reason is decorative. A single pass-rate target can hide catastrophic failures in a low-volume slice. Evaluating only the final answer misses tool misuse and data leakage.

## 19. Monitoring and observability

Track gate pass/fail by metric and slice, evaluator availability, case completion, judge disagreement, production feedback, refusal rate, citation support, cost, and latency. Store links to reports and configuration hashes in release metadata.

## 20. Testing strategies

Test the runner itself with known fixtures, incomplete runs, evaluator timeouts, duplicate results, and threshold boundaries. Calibrate judge models against human labels and measure inter-rater agreement. Include regression tests for every incident that changed a policy.

## 21. Deployment considerations

Make the gate a required CI or release-pipeline check, pin evaluator versions, and publish artifacts before deployment. Canary the candidate with automatic rollback conditions. Retain the previous model and prompt aliases for fast restoration.

## 22. Production-readiness checklist

- [ ] Datasets and configurations are versioned
- [ ] Critical safety checks are deterministic where possible
- [ ] Quality is reported by meaningful slices
- [ ] Judge metrics are calibrated against human review
- [ ] Partial runs cannot pass
- [ ] Tool side effects are isolated
- [ ] Cost and latency gates are included
- [ ] Reports are retained with release metadata
- [ ] CI or release tooling enforces the gate
- [ ] Canary and rollback conditions are defined

## 23. Troubleshooting guide

- **Score changed unexpectedly:** compare dataset, prompt, model, index, evaluator, and sampling configuration hashes.
- **Gate is flaky:** increase repeated samples, replace a judge with a deterministic assertion, or widen a statistically justified threshold.
- **Offline pass, online regression:** inspect traffic slices and distribution shift; add the failing production pattern to a privacy-safe regression set.
- **Run never finishes:** inspect queue depth, provider limits, stuck case IDs, and evaluator timeout handling.

## 24. Further reading and authoritative references

- [AI engineering reference](../references/ai-engineering.md)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [HELM evaluation framework](https://crfm.stanford.edu/helm/latest/)

**Related topics in this library:** `#51 Feature Flags`, `#53 Canary Releases`, `#58 Monitoring`, `#63 SLOs`, `#66 Observability`, `#87 Chaos Engineering`, `#117 LLM Cost & Token Budgets`, `#118 LLM Output Validation & Guardrails`.
