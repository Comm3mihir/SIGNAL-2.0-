# Proposed architecture

Staged revision · Independent FastAPI analysis reads the bounded collector snapshot. Private analysis tables, leased jobs, scoped retrieval and explicit features are described in the [staging report](docs/STAGING.md). The pilot below remains deployed.

## Deployed pilot amendment

Supabase Cron and pg_net pull bounded public samples from Vercel FastAPI into private signal2 tables. Next proxies a bounded public read. The legacy ORM remains unchanged and is never pointed at Supabase. No third party has a database writer secret. The original design below remains a proposal for later stages.


## Runtime boundaries

Use the existing Next.js, React and TypeScript application on a new Vercel project. Render a dark, compact overview with source coverage, last successful collection, changes since the previous completed run and drill-down evidence. Preserve SIGNAL colours. Show unavailable, stale and disputed states explicitly. Lazy-load maps and graphs, honour reduced motion and derive counts from the same filtered query as the detail list.

Route browser requests through Next to a separate FastAPI service. Public reads use keyset pagination, bounded filters, ETags and short cache lifetimes. Enforce limits at the API even for direct calls. No analyst token for visitors. Reserve ingestion, administration and resolution for authenticated operators. Keep credentials out of browser bundles, request logs and previews.

Run the same Python modules as a bounded scheduled task in GitHub Actions on a hosted Linux runner. Begin every six hours off the hour, with concurrency one, a five-minute deadline, read-only repository permissions and a restricted database role. Scheduling can slip. Monitor the last successful checkpoint independently of API uptime. Disable production in-process loops and request-triggered refreshes. Avoid a second queue service. PostgreSQL jobs use leases, attempt counts, retry times and terminal errors. Use transaction locks or unique leases with pooled connections.

## Isolation is a release condition

Prefer a **new Supabase project** with separate credentials, backups, private storage and quotas checked before provisioning. The current public search path, unqualified ORM tables, shared privileged roles and automatic table creation make schema-only separation unsafe. RLS alone cannot isolate owners, service keys, resource exhaustion or restores.

backend/models/database.py explicitly requires signal_v2. A standard Supabase postgres URL will fail. After approval, replace the name-only check with positive verification of the new project host or pooler tenant, role, database and a migration-installed deployment identifier before runtime writes. Bootstrap through a separately verified migration connection. Reject SIGNAL 1, unknown targets and missing configuration. If this cannot be proven, retain the guard and use a separate Neon project with signal_v2 after checking current free terms.

Use a private unexposed schema with explicit ORM mappings, revoke default public privileges, enforce RLS and deny anonymous access. Separate owner, ingestion writer and API reader. Grant narrow writes for quotas and jobs separately. Keep vector in a trusted extension schema. Use private document buckets with scoped policies and short-lived signed access later. Verify TLS, pool compatibility, cross-role denial and restore on disposable projects. Never test writes against SIGNAL 1.

## Evidence model and flow

1. Each adapter declares rights, cadence, cursor semantics and response limits. Fetch conditional updates or sequential archive windows. Store permitted metadata, canonical URL, content digest, retrieval time and parser version. Reject unexpected formats. Bound decompression, redirects and timeouts.
2. Persist source, run, document and document version separately. Uniqueness on source plus external ID and version digest makes replay safe. Commit checkpoints with accepted rows. Record missing windows. Retry transient failures with jitter and Retry-After, quarantine malformed records and expose actionable errors.
3. Link many documents to many events through claims with stance and quoted evidence where permitted. Events hold stable ID, headline, description, nullable occurrence interval and precision, countries, coordinates and precision, category, significance rationale and historical links. Documents own publication and ingestion times. Keep actors, roles, organisations and individuals as sourced links. Never substitute indexing time for occurrence. Calculate publication delay only with compatible dates.
4. Distinguish exact copies from event clustering. Group wire lineage, ownership, near-identical text and shared attribution before counting independent origins. Unknown lineage stays unresolved. Compare claims about the same actor, action, time and place. Preserve contradictions for review. Record source location diversity separately from credibility. Track reliability only against resolved claims with sample size and period.
5. Keep official claim, unverified report, verified fact, assessment, speculation and forecast distinct. Require documented review and evidence for confirmed status. Show supporting and opposing origins, gaps, recency and confidence rationale. A high-impact claim can have low confidence. No synthetic confidence percentages.

Index source cursors, canonical hashes, event time/category, claim joins and runnable jobs. Track database growth including indexes. At 70% of quota suspend backfills, at 85% pause new writes except operational records with reserved space. Never silently prune forecast evidence.

## Later capabilities

- Queue PDF, URL and structured uploads with private storage, network destination checks, size limits and isolated parsing. Chunk by section with page offsets and version hashes. Combine PostgreSQL GIN text search and pgvector via reciprocal rank fusion after access, entity, geography and time filtering. Start with exact vector search. Benchmark before adding ANN indexes.
- Compress diverse evidence into a bounded context. Treat text as untrusted. Validate citations against supplied chunk IDs and check claim support. Separate evidence, inference, conflicts and stale or absent coverage. Cache by corpus version, access scope, model and query. Reserve tokens atomically before calls, reconcile usage and allow only approved free fallback routes. Return search results when budgets expire.
- Reuse D3 and React Flow initially. Add MapLibre only if zoom or layer performance justifies tile costs. Serve viewport aggregates and load actors, dependencies, consequences and alternative scenarios on selection. Distinguish observed links from hypotheses.
- Compare statistical baselines and smoothing on rolling historical splits. Keep AI scenarios qualitative with indicators, analogies and transmission paths. Store immutable creation time, horizon, evidence snapshot, outcome definition, criteria, assumptions, indicators and optional defensible probability. Append revisions, subsequent evidence and resolutions. Pending, confirmed, refuted, partially realised and inconclusive are separate. Score only eligible binary outcomes using mean squared probability error. Preserve failures and report sample size, coverage and calibration by horizon.
