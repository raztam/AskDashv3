# Eng leads weekly (Dec 10, 2026)

Attendees: Dana M., Omer L., Yoav K., Marcus T.

- rust route optimizer: load tests showed p99 regressions on routes with 500+ stops. **new target Feb 15 2027** (was Jan 15). Yoav still owns it, Omer reviews the rollout plan
- eta latency in Berlin: Marcus profiled it, it's the db (sorry Dana). adding a read replica, should be done before the holidays
- Sep 14 postmortem follow-ups: the CI diff check for values files still isn't merged, Yoav says end of month. runbook checklist item from Noa not started
- on-call: the no-SEV3-at-night paging rule is live since Dec 1. night pages down 40%
- hiring: 1 of the 2 Berlin backend roles filled (starts Feb)
