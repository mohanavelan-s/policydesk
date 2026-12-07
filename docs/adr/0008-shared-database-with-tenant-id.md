# ADR 8: Shared database with tenant filtering
Status: accepted

## Context
Multiple organisations (such as Acme and Globex) share PolicyDesk. A customer leak is unacceptable, and one database per customer gives physical separation and simple per-tenant backup or deletion, but raises migration, connection-pool, and backup cost at small team scale.

## Options
One database per customer; shared database with `tenant_id` filtering in every query; shared database with PostgreSQL Row Level Security (RLS).

## Decision
One shared database where every business table carries `tenant_id` and every query filters by `tenant_id` (plus department) in `app/repo.py`, backed by cross-tenant tests. When moving to PostgreSQL, add RLS (`db/postgres/schema_rls.sql`) as a second lock inside the database itself.

## Consequences
One schema to migrate, low fixed cost on one server, and simple global metrics. A missing `WHERE tenant_id = ?` clause is a critical bug until RLS is active, so automated cross-tenant tests and code review must guard every query.

## Revisit when
An enterprise contract requires dedicated per-tenant storage or customer-managed encryption keys, or one large customer causes noisy-neighbor latency on shared indexes.
