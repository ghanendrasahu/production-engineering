# Example: Distributed System with RabbitMQ

Demonstrates the asynchronous backbone patterns from the skill: a producer API,
a durable queue with dead-letter exchange, an idempotent worker, bounded
retries with backoff, graceful shutdown, and replay.

The local stack is single-broker and not highly available. It is a teaching
example, not a throughput benchmark.

## Run

```bash
cd examples/distributed-systems
docker compose up --build
```

Then:

```bash
# enqueue 20 jobs (all should be processed within seconds)
curl -X POST localhost:8000/enqueue -H 'Content-Type: application/json' -d '{"n": 20}'

# watch the worker consume them
docker compose logs -f worker

# verify the queue drained
docker compose exec rabbitmq rabbitmqctl list_queues name messages

# simulate a failing job: publishes {"fail": true}; after 5 redeliveries it lands in jobs-dlq
curl -X POST localhost:8000/fail -H 'Content-Type: application/json'
docker compose exec rabbitmq rabbitmqctl list_queues name messages

# malformed message: goes straight to the DLQ
docker compose exec rabbitmq rabbitmqadmin publish routing_key=jobs payload='{bad json'
docker compose exec rabbitmq rabbitmqctl list_queues name messages
```

## What to note (maps to topics)

- Durable quorum queue + persistent messages + DLX wired at declare time (`topics/015`, `topics/020`)
- Ack-after-work in the consumer (ack only after the side effect committed)
- Worker is idempotent on `job_id` — redelivery is safe (`topics/014`)
- Prefetch bounded (`topics/044`) — each worker holds at most 10 unacked jobs
- Poison messages: malformed JSON is rejected straight to the DLQ; failing jobs
  back off exponentially and are dead-lettered after the quorum queue delivery
  limit (5)
- Graceful shutdown: SIGTERM/SIGINT stop consumption through
  `add_callback_threadsafe`, then close the channel and connection
- Producer channel is guarded by a lock because FastAPI sync endpoints run in a
  thread pool; publish failures fail the request rather than silently dropping
- No Redis PUBLISH for work that must not be lost — durable queue only

## Capacity assumptions

- Local Compose runs one RabbitMQ broker, one producer, and two worker replicas
  by default (`deploy.replicas: 2`); it is not a clustered or HA deployment.
- Queue max length is 100,000 messages. At the limit, publishes are rejected
  rather than growing memory without bound.
- Each worker prefetches 10 messages. With two workers, at most 20 unacked jobs
  are held across the demo.
- The failing-job retry path sleeps in the consumer thread (2s, 4s, 5s, 5s, 5s
  by default), so a poison message can occupy one prefetch slot while backing
  off. Production should use a delayed retry queue instead of blocking the
  consumer.
- Throughput and latency are not benchmarked here; measure your own broker,
  payload, and ack costs before capacity planning.

## Endpoints

- `GET /healthz` — producer process liveness
- `GET /readyz` — producer channel is open (503 otherwise)
- `POST /enqueue` — publish `n` jobs
- `POST /fail` — publish one failing job

## Files

`docker-compose.yml` · `Dockerfile` · `producer.py` · `worker.py`
