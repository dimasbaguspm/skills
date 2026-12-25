---
name: backend-throughput
description: Use when designing or reviewing backend endpoints, workers, or queues that must handle high concurrency and throughput. Covers bounded concurrency, backpressure, pooling, batching, idempotency, retries, and load testing to prove the limit.
---

# Backend throughput

Throughput is bounded by the first saturated resource. Find that resource, put a bound at every
fan-out, shed load when full, then measure. Adding workers before finding the bottleneck only moves
the queue.

## 1. Find the bottleneck before tuning

Estimate with Little's Law: `concurrency = throughput × latency`. If 500 req/s at 40 ms needs ~20
in flight, and your pool or worker count is 4, that is the wall — not the code's speed.

The usual bottlenecks, in order: database connections and locks, one hot row, a downstream API rate
limit, single-threaded CPU/event loop, unbounded memory or queues, then disk. Name the saturated
resource in one sentence before changing anything.

## 2. Bound every fan-out

One slow dependency must not be able to spawn unlimited concurrent work. Put a limit at:

- **Per request:** a worker pool for fan-out calls (e.g. 4–8), not `Promise.all` over 500 items.
- **Per process:** a shared semaphore for the resource, sized to what it can serve.
- **Per queue:** max depth and prefetch; a full queue rejects or pauses producers.

```ts
// Bounded runner: at most `limit` tasks in flight; callers await their own slot.
export function createLimiter(limit: number) {
  let active = 0;
  const waiting: Array<() => void> = [];
  return async function run<T>(task: () => Promise<T>): Promise<T> {
    if (active >= limit) await new Promise<void>((resolve) => waiting.push(resolve));
    active++;
    try {
      return await task();
    } finally {
      active--;
      waiting.shift()?.();
    }
  };
}
```

Tighten the limit when latency rises — that is feedback. Unbounded `Promise.all` over user-sized
input turns one slow request into a process-wide outage.

## 3. Backpressure, not buffering

- **Bounded queue:** reject with `429`/`503` + `Retry-After` when full, or await capacity. Never let
  an in-memory queue grow without a ceiling.
- **Timeouts everywhere:** connect, read, acquire, total request. Queue wait + work must fit inside
  the caller's timeout.
- **Shed early:** fail fast at the edge when the system is saturated; finishing 90% of work whose
  response is already gone wastes capacity.
- **Streaming:** do not load a whole result set to serialize it; use cursors/streams with a bounded
  page size.

## 4. Batch and pool

- **Batch fixed per-operation overhead** — DB round trips, upserts, external API calls. Bound the
  batch by count and by time (flush when full or every 10–50 ms). Batch only when the bottleneck is
  per-call overhead; batching a CPU-bound loop just adds latency.
- **Connection pools:** `pool size ≈ min(worker concurrency, DB max_connections / instances)`.
  Set acquire, idle, and statement timeouts. Do not hold a connection across an HTTP/LLM call —
  acquire after the slow call, or use a separate pool per dependency.
- **One transaction per unit of work**, short-lived; do not wrap the whole request in a transaction.

## 5. Safe concurrency

- **Idempotency first:** retries exist, so every side effect needs a unique idempotency key enforced
  by the database (unique constraint + `INSERT ... ON DUPLICATE KEY UPDATE`) or a dedupe store.
  Upsert on the key beats check-then-insert; see the `database-design` skill.
- **Optimistic concurrency:** a `version` column with compare-and-set for read-modify-write; retry
  only on a conflict, bounded times.
- **Retries:** transient errors only, exponential backoff with jitter, a max attempt count, and a
  deadline shared by all attempts. Never retry overload errors (`429`/`503` from your own system) —
  that amplifies the spike. Circuit-break when a dependency stays down.
- **Atomic DB + queue:** write an outbox row in the same transaction as the state change; a worker
  publishes and marks it sent. No dual writes.
- **Workers:** size the worker pool to the downstream, prefetch bounded, make each job idempotent,
  and use visibility timeouts/ack after success so a crash redelivers instead of losing work.
- **Deadlocks / serialization failures:** retry with jitter; acquire locks in a fixed order.

## 6. Prove it

- Load test with the real database and dependencies (k6, autocannon, or equivalent) at the target
  concurrency, not at concurrency 1.
- Record throughput, p50/p95/p99 latency, and error rate. The knee is where latency stops being
  flat — run below it, and know what breaks first.
- **Overload test at 2× expected capacity:** the system must shed load (429/503, bounded latency
  for accepted work), not collapse or OOM.
- Check the saturated resource during the test (pool wait, DB CPU/locks, queue depth) — not only
  the endpoint.

## 7. Pre-flight checklist

- [ ] Bottleneck named with evidence, not guessed.
- [ ] Every fan-out has a bound; no unbounded `Promise.all` or queue.
- [ ] Queues bounded, full behaviour defined (reject or await), timeouts on every wait and call.
- [ ] Batches bounded by size and time; pools sized and timed out; no connection held over slow I/O.
- [ ] Side effects idempotent; retries bounded with jitter; overload errors not retried.
- [ ] Outbox used instead of dual writes; workers ack after success.
- [ ] Load test at target and 2× capacity: p95 flat at target, shedding not collapsing under overload.
