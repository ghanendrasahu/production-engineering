# Case 3: A poison message stalls the queue (synthetic)

> Invented training case. Any resemblance to a real incident is coincidental.

## Symptom

Queue depth grows steadily for an hour. Workers look busy (CPU normal,
messages delivered) but the oldest message's age keeps climbing. Restarting
workers does not help; the same message comes back immediately.

## Diagnosis

One message fails deterministically — say, a payload shape the handler
cannot parse. The consumer nack-requeues it instantly. With prefetch > 1
the poison message cycles forever while good messages behind it wait
(head-of-line blocking), and every worker wastes its delivery slots on it.
Infinite immediate retry of a deterministically failing unit of work is a
livelock with extra steps.

## Fix shape

1. **Reject malformed input straight to the DLQ** (no requeue): it will
   never succeed, and a human/system can inspect it later.
2. **Bound retries with backoff + a delivery limit** (quorum queues:
   `x-delivery-limit`), so transient failures retry slowly and then
   dead-letter automatically.
3. **Alert on DLQ depth and oldest-message age**, not just queue depth —
   depth alone cannot distinguish backlog from poison.
4. **Replay deliberately:** fix the handler, then republish DLQ messages
   through the normal path so idempotency still applies.

## Lessons mapped to topics

- Retries and backoff: `topics/012-retries.md`, `topics/013-exponential-backoff.md`
- Dead-letter queues: `topics/020-dead-letter-queues.md`
- Backpressure: `topics/044-backpressure.md`
- Idempotent consumers: `topics/014-idempotency.md`

This mirrors the `examples/distributed-systems/` worker. Timelines and
counts are invented; the mechanism is the lesson.
