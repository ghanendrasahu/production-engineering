#!/usr/bin/env node
/**
 * Zero-dependency Node.js production service example.
 *
 * Demonstrates the same controls as examples/fastapi, using only the Node.js
 * standard library: liveness/readiness, structured JSON logs, Prometheus
 * metrics, bounded request bodies, per-request deadlines, idempotent writes,
 * a bounded idempotency store, and graceful shutdown.
 *
 * Run:  node server.js
 * Test: node --test test/
 */

import { createServer } from "node:http";
import { randomUUID } from "node:crypto";
import { pathToFileURL } from "node:url";

const DEFAULTS = Object.freeze({
  appName: "node-example",
  appEnv: "dev",
  host: "0.0.0.0",
  port: 8080,
  maxBodyBytes: 1_048_576,
  maxIdempotencyEntries: 10_000,
  requestTimeoutMs: 5_000,
  shutdownGraceMs: 10_000,
});

function intFromEnv(env, name, fallback) {
  const raw = env[name];
  if (raw === undefined || raw === "") return fallback;
  const value = Number.parseInt(raw, 10);
  if (!Number.isFinite(value) || value < 0) {
    throw new Error(`${name} must be a non-negative integer`);
  }
  return value;
}

export function loadConfig(env = process.env) {
  return {
    appName: env.APP_NAME || DEFAULTS.appName,
    appEnv: env.APP_ENV || DEFAULTS.appEnv,
    host: env.HOST || DEFAULTS.host,
    port: intFromEnv(env, "PORT", DEFAULTS.port),
    maxBodyBytes: intFromEnv(
      env,
      "MAX_BODY_BYTES",
      DEFAULTS.maxBodyBytes,
    ),
    maxIdempotencyEntries: intFromEnv(
      env,
      "MAX_IDEMPOTENCY_ENTRIES",
      DEFAULTS.maxIdempotencyEntries,
    ),
    requestTimeoutMs: intFromEnv(
      env,
      "REQUEST_TIMEOUT_MS",
      DEFAULTS.requestTimeoutMs,
    ),
    shutdownGraceMs: intFromEnv(
      env,
      "SHUTDOWN_GRACE_MS",
      DEFAULTS.shutdownGraceMs,
    ),
  };
}

export function log(level, event, fields = {}, stream = process.stdout) {
  stream.write(
    `${JSON.stringify({
      timestamp: new Date().toISOString(),
      level,
      event,
      ...fields,
    })}\n`,
  );
}

class Metrics {
  constructor() {
    this.counters = new Map();
    this.durations = new Map();
  }

  observe(route, status, durationSeconds) {
    const key = `${route}\u0000${status}`;
    this.counters.set(key, (this.counters.get(key) || 0) + 1);
    const current = this.durations.get(route) || { sum: 0, count: 0 };
    current.sum += durationSeconds;
    current.count += 1;
    this.durations.set(route, current);
  }

  render() {
    const lines = [
      "# HELP http_requests_total Total HTTP requests.",
      "# TYPE http_requests_total counter",
    ];
    for (const [key, value] of [...this.counters.entries()].sort()) {
      const [route, status] = key.split("\u0000");
      lines.push(
        `http_requests_total{route="${route}",status="${status}"} ${value}`,
      );
    }
    lines.push(
      "# HELP http_request_duration_seconds Request duration.",
      "# TYPE http_request_duration_seconds summary",
    );
    for (const [route, value] of [...this.durations.entries()].sort()) {
      lines.push(
        `http_request_duration_seconds_sum{route="${route}"} ${value.sum}`,
        `http_request_duration_seconds_count{route="${route}"} ${value.count}`,
      );
    }
    return `${lines.join("\n")}\n`;
  }
}

function sendJson(res, status, payload, requestId, extraHeaders = {}) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    "content-type": "application/json; charset=utf-8",
    "content-length": Buffer.byteLength(body),
    "x-request-id": requestId,
    ...extraHeaders,
  });
  res.end(body);
}

function readBody(req, limit) {
  return new Promise((resolve, reject) => {
    let total = 0;
    let tooLarge = false;
    const chunks = [];
    req.on("data", (chunk) => {
      total += chunk.length;
      if (total > limit) {
        tooLarge = true;
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      if (tooLarge) {
        const error = new Error("request body too large");
        error.code = "TOO_LARGE";
        reject(error);
        return;
      }
      resolve(Buffer.concat(chunks).toString("utf8"));
    });
    req.on("error", reject);
  });
}

function safeRequestId(headerValue) {
  if (
    typeof headerValue === "string" &&
    headerValue.length > 0 &&
    headerValue.length <= 128 &&
    /^[\x20-\x7e]+$/.test(headerValue)
  ) {
    return headerValue;
  }
  return randomUUID();
}

export function createHandler(config, state, deps = {}) {
  const metrics = deps.metrics || new Metrics();
  const logFn = deps.log || log;
  const now = deps.now || (() => process.hrtime.bigint());
  const checkDependency = deps.checkDependency || (async () => true);
  const idempotency = new Map();

  function remember(key, value) {
    if (idempotency.size >= config.maxIdempotencyEntries) {
      const oldest = idempotency.keys().next().value;
      idempotency.delete(oldest);
    }
    idempotency.set(key, value);
  }

  return async function handler(req, res) {
    const started = now();
    const requestId = safeRequestId(req.headers["x-request-id"]);
    const url = new URL(req.url || "/", "http://localhost");
    let route = "<not-found>";

    const timer = setTimeout(() => {
      if (!res.writableEnded) {
        logFn("warn", "request_timeout", { requestId, path: url.pathname });
        sendJson(
          res,
          503,
          { detail: "request deadline exceeded" },
          requestId,
        );
      }
    }, config.requestTimeoutMs);
    timer.unref?.();

    res.on("finish", () => {
      clearTimeout(timer);
      const elapsed = Number(now() - started) / 1e9;
      metrics.observe(route, res.statusCode, elapsed);
      if (!["/healthz", "/readyz", "/metrics"].includes(url.pathname)) {
        logFn("info", "request_out", {
          requestId,
          method: req.method,
          path: url.pathname,
          status: res.statusCode,
          durationMs: Math.round(elapsed * 1000 * 10) / 10,
        });
      }
    });

    logFn("info", "request_in", {
      requestId,
      method: req.method,
      path: url.pathname,
    });

    if (req.method === "GET" && url.pathname === "/healthz") {
      route = "/healthz";
      sendJson(res, 200, { status: "ok" }, requestId);
      return;
    }

    if (req.method === "GET" && url.pathname === "/readyz") {
      route = "/readyz";
      if (state.shuttingDown) {
        sendJson(
          res,
          503,
          { status: "not_ready", reason: "shutting_down" },
          requestId,
        );
        return;
      }
      try {
        await Promise.race([
          checkDependency(),
          new Promise((_, reject) =>
            setTimeout(
              () => reject(new Error("dependency timeout")),
              config.requestTimeoutMs,
            ).unref?.(),
          ),
        ]);
        sendJson(
          res,
          200,
          { status: "ready", checks: { dependency: "ok" } },
          requestId,
        );
      } catch (error) {
        logFn("warn", "readiness_failed", {
          requestId,
          error: error.name,
        });
        sendJson(
          res,
          503,
          { status: "not_ready", checks: { dependency: "error" } },
          requestId,
        );
      }
      return;
    }

    if (req.method === "GET" && url.pathname === "/metrics") {
      route = "/metrics";
      const body = metrics.render();
      res.writeHead(200, {
        "content-type": "text/plain; version=0.0.4; charset=utf-8",
        "content-length": Buffer.byteLength(body),
        "x-request-id": requestId,
      });
      res.end(body);
      return;
    }

    if (req.method === "POST" && url.pathname === "/echo") {
      route = "/echo";
      const declaredLength = Number(req.headers["content-length"] || "0");
      if (declaredLength > config.maxBodyBytes) {
        sendJson(
          res,
          413,
          { detail: "request body too large" },
          requestId,
        );
        return;
      }

      let raw;
      try {
        raw = await readBody(req, config.maxBodyBytes);
      } catch (error) {
        if (error.code === "TOO_LARGE") {
          sendJson(
            res,
            413,
            { detail: "request body too large" },
            requestId,
          );
        } else {
          sendJson(res, 400, { detail: "cannot read request body" }, requestId);
        }
        return;
      }

      let payload;
      try {
        payload = JSON.parse(raw);
      } catch {
        sendJson(res, 400, { detail: "invalid JSON" }, requestId);
        return;
      }

      const key = req.headers["idempotency-key"];
      if (typeof key !== "string" || key.length < 8 || key.length > 200) {
        sendJson(
          res,
          422,
          { detail: "Idempotency-Key header must be 8-200 characters" },
          requestId,
        );
        return;
      }
      const text = payload?.text;
      if (typeof text !== "string" || text.length < 1 || text.length > 4000) {
        sendJson(
          res,
          422,
          { detail: "text must be a string of 1-4000 characters" },
          requestId,
        );
        return;
      }

      if (idempotency.has(key)) {
        sendJson(res, 200, idempotency.get(key), requestId, {
          "idempotency-replayed": "true",
        });
        return;
      }
      const result = {
        echo: [...text].reverse().join(""),
        idempotency_key: key,
      };
      remember(key, result);
      sendJson(res, 200, result, requestId);
      return;
    }

    sendJson(res, 404, { detail: "not found" }, requestId);
  };
}

export async function createService(config = loadConfig(), deps = {}) {
  const state = { shuttingDown: false };
  const handler = createHandler(config, state, deps);
  const server = createServer((req, res) => {
    handler(req, res).catch((error) => {
      log("error", "unhandled_request_error", { error: error.name });
      if (!res.headersSent) {
        sendJson(res, 500, { detail: "internal error" }, randomUUID());
      } else {
        res.destroy();
      }
    });
  });
  server.requestTimeout = config.requestTimeoutMs;
  server.headersTimeout = Math.min(60_000, config.requestTimeoutMs + 1_000);

  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(config.port, config.host, resolve);
  });
  const address = server.address();
  const port = typeof address === "object" && address ? address.port : config.port;

  return {
    server,
    state,
    port,
    async close() {
      await new Promise((resolve) => server.close(resolve));
    },
  };
}

export async function shutdown(service, signal = "SIGTERM", logFn = log) {
  service.state.shuttingDown = true;
  logFn("info", "shutdown_started", { signal });
  await service.close();
  logFn("info", "shutdown_complete", { signal });
}

async function main() {
  const config = loadConfig();
  const service = await createService(config);
  log("info", "startup", {
    app: config.appName,
    env: config.appEnv,
    port: service.port,
  });

  const stop = (signal) => {
    const force = setTimeout(() => process.exit(1), config.shutdownGraceMs);
    force.unref?.();
    shutdown(service, signal)
      .then(() => process.exit(0))
      .catch((error) => {
        log("error", "shutdown_failed", { error: error.name });
        process.exit(1);
      });
  };
  process.on("SIGTERM", () => stop("SIGTERM"));
  process.on("SIGINT", () => stop("SIGINT"));
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  main().catch((error) => {
    log("error", "startup_failed", { error: error.message });
    process.exit(1);
  });
}
