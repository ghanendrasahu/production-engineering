# Case 2: Webhook redeliveries charge a card twice (synthetic)

> Invented training case. Any resemblance to a real incident is coincidental.

## Symptom

Support reports a handful of customers charged twice for one order. The
payment provider's logs show two successful charges with different provider
IDs, minutes apart, for the same internal order. The webhook that confirms
payment was redelivered after a slow response.

## Root cause pattern

The handler charged the card *before* recording that it had, and had no
idempotency key tied to the order. A timeout → provider redelivery →
second charge. Retries without idempotency convert at-least-once delivery
into at-least-twice side effects. This is the normal case for webhooks and
queues, not an edge case.

## Correct shape

1. **Idempotency key = the business identity** (order ID + charge purpose),
   sent to the provider and stored with the result.
2. **Record intent before the side effect** (transactional outbox or a
   `payments` row in `pending`), then charge, then mark `succeeded` —
   all reconcilable.
3. **Dedupe redeliveries** on webhook event ID *and* order ID; a repeat
   returns the stored outcome.
4. **Reconcile.** A daily job comparing provider charges to internal
   records finds the residual doubles that code missed. Refund path is
   part of the design, not an apology script.

## Lessons mapped to topics

- Idempotency: `topics/014-idempotency.md`
- Outbox and sagas: `topics/018-distributed-transactions.md`, `topics/019-saga-pattern.md`
- Webhooks: `topics/101-webhooks.md`
- DLQs for unprocessable events: `topics/020-dead-letter-queues.md`

All amounts, counts, and timelines here are invented for training.
