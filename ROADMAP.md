# Release gates

Revised seven-stage implementation and acceptance status are tracked in [STAGING.md](docs/STAGING.md). Production remains gated on four scheduled cycles and full integration evidence.

## Phase 1 in progress

Deployed isolated collector and dashboard. Baseline 19 tests passed, expanded suite 22 passed with 19 warnings. Both Next builds passed. Confirmed mobile width, filtering, pagination, source links in data, schema denial and cursor replay. Remaining gates include four scheduled cycles, full payload replay, disaster recovery, operational failure drills, rights review before expansion and usage review. No Phase 2 release.


Phase 0 ends with review of the audit, isolation choice, coverage and budget. It has no runtime changes. Keep existing deployments untouched. Each subsequent phase requires a working isolated deployment, recorded test results, rollback evidence and approval before advancing.

## Phase 1 checklist in order

- [ ] Confirm rights to reuse inherited code, account eligibility, independent service capacity, billing stops and source terms. Record destination identities separately from secrets.
- [ ] Establish a baseline in disposable infrastructure using python -m pytest -q and frontend npm ci followed by npm run build. Record failures. Preserve enterprise routes and remove generated artifacts in a separate change.
- [ ] Verify new project identity and roles. Test rejection of missing, unknown and SIGNAL 1 configuration using fixtures. Apply versioned migrations to empty PostgreSQL, restore a disposable backup and verify denied anonymous reads and writes.
- [ ] Add source registry, run ledger, cursor, document versions, claims and events with constraints and indexes. Test malformed dates, time zones, missing coordinates, corrections and duplicate wire copies.
- [ ] Implement adapters separately. Validate real formats, attribution, payload caps and sampled coverage. Replay a recorded permitted batch twice with zero additional documents or events. Keep unknown dates null.
- [ ] Configure bounded cloud scheduling, failure logs and dead-letter review. Simulate 429, timeout, overlap and crash before checkpoint. Show recovery without skipped accepted rows or duplicate jobs.
- [ ] Deploy isolated API and overview. Verify health and readiness, pagination, source links, stale and empty states, previous-run deltas, reduced motion and mobile display. Check browser assets for secrets and destinations.
- [ ] Observe four consecutive scheduled runs with developer machine off. Reconcile all displayed totals with stored queries and trace ten records or all if fewer. Confirm no inference, no billing and no SIGNAL 1 traffic. Roll back to the previous build with scheduling disabled, retaining evidence.

## Subsequent gates

| Phase | Acceptance on a working deployment |
|---|---|
| 2 · Retrieval | On a reviewed set of 30 questions report retrieval recall and unsupported answers. Require every citation to resolve, zero invented IDs, one origin for copied wires, explicit conflict and no-evidence handling, asynchronous PDF retry and enforced provider caps |
| 3 · IntelMap | Match time/category filters against database counts for ten cases. Exclude unknown locations from pins. Verify keyboard access, mobile panels, evidence and on-demand relationships |
| 4 · Forecasting | Reproduce a time-split baseline and score by hand against known outcomes. Test all five states, immutable failures, no future leakage and zero scoring of unresolved outcomes |
| 5 · Optimisation | Publish before/after retrieval, latency, cost, source diversity and calibration results. Require no open critical security findings, tested recovery and measured use within approved limits |

For review, read the linked documents and reply in this chat with approval or specific revisions. No dashboard actions or credentials are required now. Provide provider-specific browser steps, validation and rollback against the approved targets before any setup.
