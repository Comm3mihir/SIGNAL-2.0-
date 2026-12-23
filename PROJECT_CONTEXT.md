# SIGNAL 2 | Phase 0 audit

Current handoff · Development branch dev/intelligence, based on phase1/foundation. [Validation and outstanding work](docs/STAGING.md) supersede earlier phase numbering. Do not deploy from this branch until all gates pass.

## Phase 1 handoff · 23 December 2026

The user approved proceeding after creating SIGNAL-2.0- in Ireland. The only permitted production database target is qfuqpusymlgjicpsmjcz. Initial manual collection stored 60 records across 46 documents. Anonymous schema access was denied. Both existing checkpoints returned zero new rows on replay with empty payloads. See docs/PILOT.md for deployment and outstanding gates. Earlier Phase 0 findings below are historical.


23 December 2026 UTC · Architecture review pending · No deployment

**Recommendation** — Preserve the existing application and build an isolated, scheduled evidence pipeline first. Start with a narrow, labelled selection of GDELT records and Federal Reserve releases. A successful collection means a source published or indexed a report. It does not verify the reported event.

## What exists

Compared clean default-branch snapshots of [SIGNAL 1 at 624cacb](https://github.com/Comm3mihir/signal-intelligence-engine/tree/624cacb) and [SIGNAL 2 at e8eb9b3](https://github.com/Comm3mihir/SIGNAL-2.0-/tree/e8eb9b3). Static review and provider metadata only. No application startup, test suite, secret inspection or production writes. No live health or data quality certification.

SIGNAL 2 is a close derivative. It changes routing, database checks, deployment instructions, ports (13000/18000), startup visuals and parts of intelligence processing. It omits the older tracked SQLite file and Next build directory. It still tracks Python bytecode. No scheduled workflow was present under .github/workflows. Existing docs describe Neon plus Supabase Cron, which is a configuration proposal, not evidence of a running installation.

| Connected inventory | Observed | Consequence |
|---|---|---|
| Vercel | Hobby team with signal-intelligence-engine and an unrelated project | No distinct SIGNAL 2 frontend visible |
| Render | signal-intelligence-engine, free web service, automatic deploy from SIGNAL 1 main | Never repoint this service. Free hours are workspace-wide |
| Supabase | One healthy Singapore project, PostgreSQL 17.12, postgres database about 14 MB, vector installed, pg_cron absent, no storage buckets or signal2 schema | Active SIGNAL 1 data. No safe shared deployment established |
| Supabase metadata | RLS enabled on inspected public intelligence tables. Reported estimates include 1,552 intel_articles, 66 intelligence_records, 5 intel_jobs and zero intel_embeddings and intel_forecasts | Counts are inventory estimates only. No proof that embeddings or forecasts work. No registered migrations or Edge Functions returned |

Other accounts, Neon resources, external schedulers, actual connection strings, backups, billing headroom and effective access policies remain unverified. Matching names and tables cannot prove which database a live process uses.

## Reuse assessment

| Existing code in SIGNAL 2 | Retain | Review before use |
|---|---|---|
| backend/research/world_intelligence.py | RSS parsing, feed configuration, DOC mapping and snapshot retrieval | Separate market and news work, preserve missing dates, remove English-only selection from global claims |
| backend/api/intelmap.py and backend/intelmap/jobs.py | Authenticated tick, article archive, job claiming and duplicate guards | Split ingestion from generation. Session advisory locks need a stable connection. Test leases and crash recovery |
| backend/intelmap/models.py, metrics.py and migrate.py | Evidence, forecast terms, revisions, resolutions, scoring and immutable history intent | Replace startup DDL with reviewed migrations. Verify trigger coverage and scoring against independent outcomes |
| backend/intelmap/access.py, gateway.py and embeddings.py | Access checks, usage accounting, provider routing and similarity utilities | Verify distributed budgets, disabled paid routes and indexed search before public use |
| frontend/next.config.js, src/lib/api-url.ts under frontend | Same-origin client paths and rejection of known SIGNAL 1 hosts | Add exact destination allowlist. Reject aliases and preview misconfiguration |
| frontend/src/app and components, backend/risk, tests | Navigation, visual identity, existing geographic and graph dependencies, enterprise workflows and regression tests | Keep routes compatible. Separate demo records, disable intrusive startup motion and validate mobile accessibility |

Follow AGENTS.md. Read [decisions](DECISIONS.md), [architecture](ARCHITECTURE.md), [source checks](DATA_SOURCES.md) and [gates](ROADMAP.md) before coding. The older docs/ directory describes inherited behavior. No Phase 1 permission has been given.
