# Postmortem: ETA predictions down for EU customers (Sep 14, 2026)

Severity: **SEV1**. Status: action items in progress.
Incident commander: Noa Barak. Author: Marcus Tal.

## Summary

On Monday, September 14, 2026, the eta-service returned errors for every EU customer for **2 hours and 17 minutes** (09:42 to 11:59 CEST). Live tracking pages showed "ETA unavailable" and 38 customers opened support tickets. US customers were not affected.

## Root cause

The eta-service caches road-speed data in Redis. A config change on September 12 lowered the Redis memory limit in the EU cluster from 8 GB to 2 GB, copied by mistake from the staging values. Redis started evicting the road-speed keys, every request fell through to a slow Postgres query, the connection pools filled up and the service failed its health checks.

The change passed review because the staging and production values files look identical apart from that one line.

## Timeline (CEST)

- 09:42 First alert: eta-service error rate above 5% in eu-central-1.
- 09:50 The on-call engineer, Yoav Katz, acknowledges, declares a SEV1 and pages the incident commander.
- 10:05 Status page updated.
- 10:40 Rolled back the last eta-service deploy in Argo CD. No effect: the config change was older than the deploy.
- 11:31 Marcus spots the Redis evictions in Grafana.
- 11:48 Memory limit restored to 8 GB.
- 11:59 Error rate back to normal.

## What went well

The status page was updated 23 minutes after the first alert, inside the 30-minute target.

## What went badly

- The rollback cost 50 minutes, because the real change wasn't in the last deploy.
- There was no alert on Redis evictions.

## Action items

| Item | Owner | Status |
|---|---|---|
| Alert when Redis evicted_keys > 0 | Marcus | Done |
| Separate staging and production values files, with a CI diff check | Yoav | In progress |
| Add "check recent config changes" to the on-call runbook checklist | Noa | Open |
