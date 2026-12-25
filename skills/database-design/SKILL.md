---
name: database-design
description: Use when designing or changing a MySQL or MariaDB schema, adding tables, columns, or indexes, reviewing queries, or writing migrations. Covers access patterns, keys and constraints, InnoDB indexing, EXPLAIN checks, and online-safe migrations.
---

# Database design (MySQL / MariaDB)

Target InnoDB on MySQL 8.0+ or MariaDB 10.6+. Design from the queries backwards: a schema is good
when the common reads and writes are cheap and the invariants hold in the database, not only in
application code.

## 1. List the access patterns first

No schema before these questions are answered for the real workload:

| For each read or write | Record |
| --- | --- |
| Query | exact filters, joins, sort, page size |
| Rate | reads/writes per second at peak, expected rows |
| Uniqueness | what must never duplicate (email, order number, slug) |
| Ownership | which table owns each fact |
| Budget | latency target, hot vs. archival data |

The access patterns decide indexes, keys, and whether a denormalized column is worth its write cost.
If nobody can name the queries, the schema is a guess.

## 2. Keys, constraints, types

- **Engine:** InnoDB only — transactions, foreign keys, row locks. Never MyISAM.
- **Primary key:** `BIGINT UNSIGNED AUTO_INCREMENT` for internal IDs. InnoDB clusters rows by PK and
  stores the PK in every secondary index, so a random UUIDv4 PK splits pages and bloats every index.
  If IDs are exposed externally, keep the auto-increment PK and add a `UNIQUE` public id
  (`BINARY(16)` for UUIDv7/ULID, or a compact random string).
- **Natural keys become `UNIQUE NOT NULL` columns**, not the primary key.
- **Foreign keys** where the relationship is required, with an explicit `ON DELETE` action
  (`RESTRICT` by default; `CASCADE` only for owned child rows). InnoDB auto-creates an index on an
  FK column if none exists — do not leave a second duplicate index on it.
- **`NOT NULL` is the default.** Nullable columns need a reason and a query that handles null.
- **`CHECK` constraints** for domain invariants (`price_cents >= 0`, `ends_at > starts_at`).
  Enforced on MySQL 8.0.16+ and MariaDB 10.2.1+; older MySQL parses and ignores them.
- **Timestamps:** `DATETIME(3)` in UTC (application converts). Use `TIMESTAMP(3)` only if all values
  stay inside 1970–2038; it also applies session time-zone conversion. Never mix the two.
- **Money:** `DECIMAL(p,2)` or integer cents — never `FLOAT`/`DOUBLE`.
- **Statuses:** `VARCHAR(32)` + `CHECK`, not `ENUM` (evolving an enum is a table rebuild).
- **JSON:** only for opportunistic attributes, never for fields you filter on. MariaDB's `JSON` is
  a `LONGTEXT` alias; neither server indexes JSON directly — use a generated column + index.
- **Text and charset:** `utf8mb4` everywhere. Pick one collation per database (MySQL 8
  `utf8mb4_0900_ai_ci`; MariaDB `utf8mb4_uca1400_ai_ci` on 10.10+, else `utf8mb4_general_ci`) and
  never join columns with different collations.
- Normalize to third normal form until a measured read demands denormalization. When you
  denormalize, name the single writer that keeps the copy in sync.

## 3. Index from queries, not from every column

- **Composite order:** equality columns first, then range, then sort. Leftmost-prefix rule:
  `(tenant_id, created_at)` serves `WHERE tenant_id = ? ORDER BY created_at DESC`, but not a query
  on `created_at` alone.
- **Covering:** every secondary index already contains the PK columns. Add other selected columns
  to the index only when `EXPLAIN` shows lookups back to the clustered index matter.
- **No partial indexes** in MySQL/MariaDB. For a hot subset, index a generated column
  (`open_flag TINYINT AS (status = 'open') STORED`, indexed) or lead a composite index with the
  status when most queries filter on it.
- **Unique index** for business invariants — it holds under concurrency where a `SELECT` cannot.
- **Index FK columns** used in joins or lookups (InnoDB adds one where missing; verify it is the
  index you want and not a duplicate). Watch `EXPLAIN` for `Using index` vs. table lookups.
- **No speculative indexes.** Every index taxes every write and consumes buffer pool. Find unused
  ones with `sys.schema_unused_indexes` (MySQL) or `information_schema` statistics and drop them.

Verify hot queries with the real planner:

```sql
-- MySQL 8.0.18+: runs the query and shows actual rows/time
EXPLAIN ANALYZE
SELECT id, total_cents FROM orders
WHERE tenant_id = ? AND status = 'paid'
ORDER BY created_at DESC LIMIT 50;

-- MariaDB: ANALYZE FORMAT=JSON SELECT ... (also has EXPLAIN FORMAT=JSON)
ANALYZE FORMAT=JSON
SELECT id, total_cents FROM orders
WHERE tenant_id = ? AND status = 'paid'
ORDER BY created_at DESC LIMIT 50;
```

Look for: `type: ALL` (full table scan) or `index` on a large table, `rows` far above rows
returned, `Using filesort` or `Using temporary` on a hot query, `Using join buffer` (block nested
loop), nested loops over a big outer set. Add or adjust an index, re-run, compare.

## 4. Queries that scale

- Delete N+1 loops: one `WHERE id IN (?, ?, ...)` or a join, not one query per row. Cap placeholder
  batches (a few hundred to ~1000).
- Select only needed columns; avoid `SELECT *` on wide tables.
- Bulk write with `INSERT ... ON DUPLICATE KEY UPDATE`, not row-by-row round trips. (MySQL 8.0.20+
  deprecates `VALUES(col)` in favour of a row alias `AS new ... new.col`; MariaDB uses `VALUES(col)`.)
  Avoid `INSERT IGNORE` as a blanket upsert — it also swallows FK and truncation errors.
- Page with keyset pagination: `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC
  LIMIT 50`. No deep `OFFSET` / `LIMIT 10000, 50`.
- Do aggregation in SQL when the result is small; do not ship raw rows to the app to count them.

## 5. Concurrency at the database

- **Race-safe insert:** let a `UNIQUE` index decide, then handle the duplicate error or
  `ON DUPLICATE KEY UPDATE`. Never `SELECT` then `INSERT` as an existence check.
- **Lost updates:** compare-and-set —
  `UPDATE accounts SET balance_cents = balance_cents - ?, version = version + 1 WHERE id = ? AND version = ?`.
  Check affected rows (`ROW_COUNT()` / driver `affectedRows`); zero means someone else won.
- **Counters** update in one statement (`SET n = n + 1`), never read-modify-write.
- **Locks:** InnoDB defaults to REPEATABLE READ, where range scans take gap locks and can deadlock
  more than expected. Keep transactions short, acquire locks in a consistent order, do not call
  external services inside a transaction. Retry MySQL/MariaDB error 1213 (deadlock) and 1205 (lock
  wait timeout) with backoff and jitter. Consider READ COMMITTED (with `binlog_format=ROW`) for
  write-heavy workloads where gap locks hurt.
- **Short row locks:** `SELECT ... FOR UPDATE` only on the rows you need; `SKIP LOCKED` (MySQL 8.0+,
  MariaDB 10.6+) for queue-style claiming.
- **Idempotency:** an upsert keyed by a unique idempotency key makes retries safe.

## 6. Migrations that do not lock production

MySQL and MariaDB have no `CREATE INDEX CONCURRENTLY` and no `NOT VALID` constraints. Use online
DDL where the server supports it, and a shadow-table tool for long rebuilds:

- `ALTER TABLE ... ALGORITHM=INSTANT` for metadata-only changes (adding a column at the end on
  MySQL 8.0.12+ / MariaDB 10.3+; check the version).
- `ALTER TABLE ... ADD INDEX ..., ALGORITHM=INPLACE, LOCK=NONE` for index builds. If the requested
  algorithm is unsupported the statement fails instead of silently locking — good.
- Long table rebuilds or big tables: `pt-online-schema-change` or `gh-ost`.
- A long-running read blocks DDL on a metadata lock and queues every query behind it. Keep DDL
  short, set a low `lock_wait_timeout` for the migration session, run at low traffic.
- There is no column rename in place: add the new column, copy/backfill, switch reads and writes,
  then drop the old one.

Expand → migrate → contract so old and new code both run during deploy:

1. **Expand:** add a nullable column / new table / loose constraint. Old code still works.
2. **Backfill in PK batches:** `UPDATE ... SET ... WHERE id BETWEEN ? AND ? AND new_col IS NULL`;
   commit each batch, sleep between batches. Make it restartable and idempotent.
3. **Index and enforce:** add the index online (INPLACE) after the data exists; adding a foreign key
   or `CHECK` scans and locks the table — clean the data first and schedule low traffic.
4. **Switch:** deploy code that writes the new shape. Verify no reads of the old column remain.
5. **Contract:** drop old columns/constraints in a later deploy. Dropping a column is fast, but
   wait until no reader uses it.

Every migration has a rollback path or an explicit "irreversible, backup first" note. Test against a
production-sized snapshot; a local empty table proves nothing about lock time.

## 7. Pre-flight checklist

- [ ] Access patterns listed with rate and latency budget.
- [ ] InnoDB; PK is compact and ordered; external ids are `UNIQUE`, not random PKs.
- [ ] Every invariant that can be a `NOT NULL` / `UNIQUE` / `CHECK` / FK is one.
- [ ] FK columns indexed once; no unused or speculative indexes.
- [ ] Hot queries checked with `EXPLAIN` / `EXPLAIN ANALYZE` / `ANALYZE FORMAT=JSON`.
- [ ] No N+1, no deep `OFFSET`, no read-modify-write outside compare-and-set.
- [ ] Migration uses online DDL or a shadow-table tool; backfill batched; irreversible steps flagged.
- [ ] Timestamps `DATETIME(3)` UTC (or `TIMESTAMP(3)` within range); money `DECIMAL`/integer cents;
      `utf8mb4` collation consistent.
