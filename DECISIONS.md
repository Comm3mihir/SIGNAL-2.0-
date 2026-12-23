# Decisions awaiting review

Staging uses explicit feature flags and service capabilities. Analysis is tested against disposable PostgreSQL. Production stays on the existing project and schedule. [Review deployment gates](docs/STAGING.md).

## Phase 1 amendment

Use Vercel Hobby for two independent noncommercial pilot projects and the new free Supabase project. GitHub denied Actions secrets access. Automatic review rejected storing an ingestion credential on Vercel. Supabase now schedules pulls, retaining all write access. Vercel holds only the new project's publishable read key. Render is unchanged. Vercel usage shares Hobby team quotas. Do not enable paid upgrades.


1. Keep the existing stack and interfaces. Use a scheduled Python batch and a read-oriented API. This gives up continuous coverage for a measurable pilot without an always-on worker.
2. Require a separate database project. Prefer Supabase with a stronger deployment identity check. Keep dedicated Neon as fallback. Never enable Cron in SIGNAL 1.
3. Limit collection to sampled GDELT exports and Board announcements. Label both by provenance. Defer AI, automatic verification and wider distribution until evidence and licensing gates pass.
4. Protect SIGNAL 1 quotas as well as its data. Do not deploy a second service into an unverified shared budget.

## Incremental monthly estimate in USD

| Resource | Pilot target | Constraint and response |
|---|---:|---|
| [Supabase Free](https://supabase.com/pricing) | $0 | Two free projects subject to account eligibility, 500 MB database per project, 1 GB storage and 5 GB egress advertised. Verify shared limits, inactivity and backup arrangements. Reserve capacity for indexes |
| [Vercel Hobby](https://vercel.com/docs/plans/hobby) | $0 | Only eligible personal noncommercial use. Check team usage and project limits. Do not assume commercial eligibility |
| [Render Free](https://render.com/docs/free) | $0 conditional | Sleeps after 15 idle minutes. 750 hours per workspace per month. Two continuously active services could consume 1,488 hours in 31 days. Require independent eligible capacity or evaluate a separate serverless FastAPI deployment before launch |
| [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | $0 conditional | Four runs daily × 31 days × five billed minutes gives 620 runner minutes before CI, retries and overhead. Check included Linux minutes, repository visibility and hard spending controls |
| Data, inference, tiles and monitoring | $0 | Public pilot data, no model calls, existing geography and redacted provider logs only |

**Target total $0/month**, conditional on eligibility and available quotas. This is a prototype budget without uptime guarantees. If any quota is unavailable, pause provisioning and request review. No automatic upgrades, payment methods or paid inference. Measure retained bytes, egress, execution minutes and error rates during pilot. Free backups and shared billing capacity have not been verified.
