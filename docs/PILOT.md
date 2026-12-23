# SIGNAL 2 pilot operations

[Dashboard](https://signal-2-observatory.vercel.app) · [JSON](https://signal-2-collector.vercel.app/api/overview) · [Supabase](https://supabase.com/dashboard/project/qfuqpusymlgjicpsmjcz) · [Vercel](https://vercel.com/comm3gng)

Vercel received source deployments from the repository with project roots pilot and frontend. Git pushes do not automatically deploy them. Deploy only reviewed files. The frontend switches to pilot mode on the exact collector origin. The collector has a fixed Supabase URL and SIGNAL_PUBLIC_KEY from Supabase Project Settings → API Keys → Publishable key. Never supply service_role, a secret key or DATABASE_URL to either pilot project. Frontend SIGNAL_BACKEND_URL is the collector HTTPS origin without a trailing slash. Check the health link and compare the collection log against the JSON endpoint after changes.

Supabase migration signal2_pilot installed the private tables, read RPC and scheduled jobs. The repository migration is a record of the applied change. Do not rerun it. Supabase Dashboard → Integrations → Cron shows signal2_sample at 00:17, 06:17, 12:17 and 18:17 UTC and signal2_save two and six minutes later. Network timeouts and connection failures receive one adapter retry. Inspect errors in runs and Cron history. A repeated GDELT checkpoint leaves the earlier success timestamp intact. No gap recovery yet.

After four scheduled windows, open the new project's SQL Editor → New query, run the following read-only check and compare with Cron history. Exclude the initial manual poll. Require both feeds in each window with no errors. A zero increment can mean unchanged coverage.

```sql
select received, source, added, error, cursor_id
from signal2.runs order by received desc limit 12;
```

Stop on a failing window and inspect the collector project → Logs for the corresponding time. Verify Vercel team Usage and Supabase organization Usage before expanding. At 425 MB database size polling raises an error. No automatic deletion. Supabase Cron and network response history also consume storage.

To pause, switch off both jobs in Cron and verify they are inactive. To roll back a release, open the affected Vercel project → Deployments → last known good deployment → Promote to Production. With no prior deployment, pause the affected project in Settings instead. Preserve the database. Resume only after confirming the API and dashboard independently. Never modify signal-intelligence-engine.

Validation used disposable SQLite, npm ci and production builds, synthetic adapter fixtures and live browser smoke tests. No sustained traffic test, scheduled cycle certification or backup restore has been performed. The first sample contained GDELT index timestamps ahead of database receipt time. Treat source clocks as untrusted and do not calculate publication delay from them.
