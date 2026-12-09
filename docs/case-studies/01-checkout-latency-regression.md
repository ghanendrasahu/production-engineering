# Case 1: Checkout p99 latency after a deploy (synthetic)

> Invented training case. Any resemblance to a real incident is coincidental.

## Symptom

Thirty minutes after a routine deploy, checkout p99 latency is 4× baseline
while p50 is almost unchanged. Error rate is flat. The on-call engineer sees
database CPU at 35% — "not the database" — and the queueing theory in their
head says the tail must be somewhere with a bounded wait.

## First three diagnostic steps

1. **Scope the tail.** Split p99 by endpoint, region, and deploy cohort
   (new version vs old). If only the new version is slow, the deploy is the
   change: `git log` the window before reading dashboards.
2. **Find where time is spent.** One trace from the slow cohort: is the tail
   in application time, DB time, or waiting on a connection? A trace answers
   this in minutes; CPU graphs argue for hours.
3. **Check bounded resources.** Connection-pool wait time, thread-pool queue
   depth, and downstream client timeouts. A saturated pool inflates p99
   while p50 stays healthy — exactly this signature.

## Illustrative resolution

The deploy added a per-request availability check that reused the request
DB session. Under concurrency the pool (sized for the old load shape)
queued waiters; each waiter held a web worker, so tail latency compounded.
Fix: size the pool from measured concurrency, fail fast with a bounded
acquire timeout, and add a pool-wait metric + alert. Roll back first if
orders are being lost; optimize second.

## Lessons mapped to topics

- Latency percentiles and tail behavior: `topics/091-latency.md`, `topics/093-p99-latency.md`, `topics/094-tail-latency.md`
- Connection pools: `topics/028-connection-pooling.md`
- Tracing to localize time: `topics/060-distributed-tracing.md`
- SLOs and burn alerts: `topics/063-slos.md`, `topics/064-slis.md`

Numbers above are storyline, not measurements. Measure your own pool waits.
