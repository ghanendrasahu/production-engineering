import assert from "node:assert/strict";
import test from "node:test";

import { createService, loadConfig } from "../server.js";

function testConfig() {
  return {
    ...loadConfig({}),
    host: "127.0.0.1",
    port: 0,
    requestTimeoutMs: 2_000,
    maxBodyBytes: 64,
    maxIdempotencyEntries: 2,
  };
}

async function withService(deps, fn) {
  const service = await createService(testConfig(), {
    ...deps,
    log: () => {},
  });
  try {
    await fn(service, `http://127.0.0.1:${service.port}`);
  } finally {
    await service.close();
  }
}

test("healthz and readyz report liveness and readiness", async () => {
  await withService({}, async (_service, base) => {
    const health = await fetch(`${base}/healthz`);
    assert.equal(health.status, 200);
    assert.deepEqual(await health.json(), { status: "ok" });

    const ready = await fetch(`${base}/readyz`);
    assert.equal(ready.status, 200);
    assert.deepEqual(await ready.json(), {
      status: "ready",
      checks: { dependency: "ok" },
    });
  });
});

test("readiness fails when the dependency check fails", async () => {
  await withService(
    { checkDependency: async () => { throw new Error("db down"); } },
    async (_service, base) => {
      const response = await fetch(`${base}/readyz`);
      assert.equal(response.status, 503);
      const body = await response.json();
      assert.equal(body.checks.dependency, "error");
    },
  );
});

test("metrics expose bounded route labels", async () => {
  await withService({}, async (_service, base) => {
    await fetch(`${base}/healthz`);
    await fetch(`${base}/nope`);
    const response = await fetch(`${base}/metrics`);
    assert.equal(response.status, 200);
    const text = await response.text();
    assert.match(text, /http_requests_total\{route="\/healthz",status="200"\}/);
    assert.match(text, /http_requests_total\{route="<not-found>",status="404"\}/);
  });
});

test("echo is validated and idempotent", async () => {
  await withService({}, async (_service, base) => {
    const body = JSON.stringify({ text: "hello" });
    const first = await fetch(`${base}/echo`, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "idempotency-key": "test-key-1",
      },
      body,
    });
    assert.equal(first.status, 200);
    const firstBody = await first.json();
    assert.deepEqual(firstBody, { echo: "olleh", idempotency_key: "test-key-1" });

    const second = await fetch(`${base}/echo`, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "idempotency-key": "test-key-1",
      },
      body,
    });
    assert.equal(second.status, 200);
    assert.equal(second.headers.get("idempotency-replayed"), "true");
    assert.deepEqual(await second.json(), firstBody);
  });
});

test("invalid input is rejected without crashing", async () => {
  await withService({}, async (_service, base) => {
    const missingKey = await fetch(`${base}/echo`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ text: "hi" }),
    });
    assert.equal(missingKey.status, 422);

    const invalidJson = await fetch(`${base}/echo`, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "idempotency-key": "test-key-2",
      },
      body: "{bad json",
    });
    assert.equal(invalidJson.status, 400);

    const oversized = await fetch(`${base}/echo`, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "idempotency-key": "test-key-3",
      },
      body: JSON.stringify({ text: "x".repeat(200) }),
    });
    assert.equal(oversized.status, 413);
  });
});

test("unknown route returns 404", async () => {
  await withService({}, async (_service, base) => {
    const response = await fetch(`${base}/does-not-exist`);
    assert.equal(response.status, 404);
  });
});

test("draining readiness fails before shutdown completes", async () => {
  await withService({}, async (service, base) => {
    service.state.shuttingDown = true;
    const response = await fetch(`${base}/readyz`);
    assert.equal(response.status, 503);
    assert.equal((await response.json()).reason, "shutting_down");
  });
});
