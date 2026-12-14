# Training case studies

> **Synthetic training material.** Every case study here is invented for
> teaching. Names, companies, metrics, and timelines are illustrative — they
> describe no real system, incident, or customer. Do not cite them as
> evidence about any real organization.

Real, anonymized submissions replace these as they are verified (tracked in
issue #18). Until then these exist so readers can practice the response
patterns from the topics without mistaking a story for a measurement.

| # | Case | Topics practiced |
|---|---|---|
| 1 | [Checkout p99 latency after a deploy](01-checkout-latency-regression.md) | Triage, tracing, connection pools, SLOs |
| 2 | [Webhook redeliveries charge a card twice](02-webhook-double-charge.md) | Idempotency, outbox, DLQ, reconciliation |
| 3 | [A poison message stalls the queue](03-poison-message-stall.md) | Retries/backoff, delivery limits, worker isolation |

## Disposition

All case studies currently published here are synthetic training material. Real,
anonymized submissions are solicited through issue #18 and will be added only
after verification: the analysis must be blameless, and the write-up must not
contain customer-identifying details. Until such submissions are verified, the
synthetic cases remain clearly labeled as training material.

## How to use

For each case: read the symptom, write your first three diagnostic steps and
what evidence would change your mind, then compare with the analysis. The
point is the *method* — classify severity, bound the blast radius, and verify
the fix — not the fictional numbers.
