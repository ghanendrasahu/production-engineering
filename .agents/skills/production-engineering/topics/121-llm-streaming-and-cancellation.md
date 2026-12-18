---
topic: 121
title: LLM Streaming & Cancellation
category: K
skill: production-engineering
status: stable
---

# 121 — LLM Streaming & Cancellation

## 1. Topic name and metadata

- **Number:** 121 of 121
- **Title:** LLM Streaming & Cancellation
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/121-llm-streaming-and-cancellation.md`

## 2. What it is

LLM streaming delivers generated output incrementally, while cancellation stops or abandons work when the client disconnects, deadline expires, budget is exhausted, or policy requires termination.

## 3. Why it exists

Users perceive time to first token more strongly than total generation time, but streamed output creates partial-response, cleanup, moderation, and billing challenges.

## 4. The engineering problem it solves

The service must provide responsive output without leaking partial sensitive content, leaving provider work running, duplicating billing, or confusing clients about whether a response completed.

## 5. How it works internally

The server opens a provider stream, reads chunks under a deadline, validates framing, and forwards safe events to the client. A cancellation signal propagates from client disconnect through the request task to the provider connection and any tool work. The stream ends with an explicit completion, error, or cancellation event when the protocol supports it.

## 6. Architecture and design principles

Treat chunks as transport events, not complete messages. Bound output and buffering, flush deliberately, and make completion state explicit. Apply policy before forwarding sensitive content where possible. Cancellation is best effort; accounting and cleanup must handle work that already reached the provider.

## 7. When to use it

Use streaming for interactive chat, long generation, progress feedback, and workflows where early tokens materially improve user experience.

## 8. When NOT to use it

Do not stream when the consumer requires an atomic validated object, when partial data is dangerous, or when buffering is simpler and latency is acceptable.

**Alternatives:** polling a job resource, server-sent progress events, or a single validated response.

## 9. Implementation strategies

Define a protocol with event types such as `start`, `delta`, `usage`, `complete`, and `error`. Include request ID, sequence number, and schema version. Detect disconnects, cancel the provider task, and close resources in a `finally` block.

```python
async def stream_answer(provider, request, disconnect):
    sequence = 0
    try:
        async for delta in provider.stream(request):
            if await disconnect.is_disconnected():
                break
            yield {"type": "delta", "sequence": sequence, "text": delta}
            sequence += 1
    finally:
        await provider.close()
```

## 10. Production-grade implementation

**Scenario:** a chat endpoint streams a response over Server-Sent Events and charges usage by provider-reported tokens.

Validate the request before opening the stream, create a bounded budget, and emit a start event with a request ID. Forward only permitted chunks, monitor the deadline, and terminate on disconnect. On normal completion emit usage and a completion marker. On cancellation record whether the provider acknowledged cancellation and reconcile usage asynchronously. Do not retry a partially emitted generation automatically unless the client explicitly starts a new idempotent request.

Canary streaming by route, measure disconnect rates and first-token latency, and retain a non-streaming fallback. Rollback disables streaming for the route while preserving the same authorization and budget controls.

## 11. Code examples (inline in section 9)

The example shows cleanup but not a complete wire protocol. Production code must distinguish client disconnect from provider error and must not emit a successful completion after an interrupted stream.

## 12. FastAPI integration where relevant

FastAPI can return a `StreamingResponse`, but the generator must observe cancellation and release the provider connection. Set media type and cache headers deliberately, and avoid yielding unvalidated JSON fragments unless the client protocol defines framing.

```python
from fastapi.responses import StreamingResponse

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    return StreamingResponse(
        stream_answer(provider, request, request),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )
```

## 13. Distributed-system considerations

Proxies may buffer or terminate idle streams, and disconnect signals can be delayed. Propagate request IDs and deadlines through workers. If generation is queued, cancellation needs a durable task state and a worker check; killing the client connection alone does not stop queued work.

## 14. AI/ML/LLM application examples where relevant

For tool-using agents, do not stream tool arguments to an executor before the complete structured call has passed validation. Stream user-visible text separately from internal reasoning or sensitive tool data, and stop the stream if a policy check fails.

## 15. Security considerations

Use authentication and authorization before opening the stream, limit origins and connection lifetime, and prevent cross-tenant data in shared buffers. Avoid exposing hidden prompts, credentials, internal traces, or unvalidated markup. Apply output encoding at the client sink.

## 16. Performance considerations

Track time to first token, inter-chunk gap, completion time, bytes, active streams, and cancellation cleanup time. Bound per-connection buffers and concurrent streams. Heartbeats can keep intermediaries from timing out, but they consume capacity and must not hide a stuck provider.

## 17. Common mistakes

Ignoring disconnects; buffering the entire response accidentally; missing a final marker; retrying after partial output; using one global stream queue; allowing unbounded output; and counting client-visible chunks as provider usage.

## 18. Anti-patterns

A stream that returns HTTP success before the model has produced a result cannot communicate failure through status alone. Sending raw provider events couples clients to one vendor. Treating cancellation as guaranteed lets work and cost leak during provider hangs.

## 19. Monitoring and observability

Emit active streams, first-token latency, completion latency, chunk gaps, disconnects, cancellations, provider cancel acknowledgements, bytes, usage reconciliation, and stream errors. Trace the stream lifecycle without recording raw generated content by default. Alert on stuck streams and cleanup lag.

## 20. Testing strategies

Test client disconnect before first token, mid-stream, and after completion; provider timeout; malformed chunk; slow consumer; proxy buffering; budget exhaustion; cancellation races; and duplicate client retries. Use a fake provider that records whether close and cancel were called.

## 21. Deployment considerations

Configure proxy idle timeouts, buffering, maximum connection age, and worker shutdown behavior. Drain active streams on deploy with a deadline and communicate interruption clearly. Canary the protocol and keep a non-streaming route available for rollback.

## 22. Production-readiness checklist

- [ ] Stream protocol has versioned event and completion semantics
- [ ] Request validation and authorization happen before streaming
- [ ] Output, time, buffer, and connection limits are bounded
- [ ] Client disconnect propagates to provider and tools
- [ ] Provider usage is reconciled after cancellation
- [ ] Partial output is never reported as complete
- [ ] Sensitive content is not streamed before policy checks
- [ ] Proxy buffering and idle timeouts are configured
- [ ] Active streams drain safely during deploy
- [ ] Non-streaming fallback and rollback are tested

## 23. Troubleshooting guide

- **Client sees no incremental output:** inspect proxy buffering, media type, flush behavior, and heartbeat configuration.
- **Provider keeps running after disconnect:** trace cancellation propagation and provider close acknowledgment; add a worker-side deadline.
- **Partial answer marked successful:** inspect completion marker handling and error paths; make completion an explicit state transition.
- **Active streams exhaust workers:** inspect connection age, client read speed, output limits, and per-tenant concurrency.

## 24. Further reading and authoritative references

- [WHATWG Server-Sent Events](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [FastAPI StreamingResponse](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)
- [AI engineering reference](../references/ai-engineering.md)

**Related topics in this library:** `#11 Timeouts`, `#12 Retries`, `#22 WebSockets`, `#24 Server-Sent Events`, `#44 Backpressure`, `#56 Health Checks`, `#91 Latency`, `#117 LLM Cost & Token Budgets`, `#118 LLM Output Validation & Guardrails`.
