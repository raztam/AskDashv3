# On-call Runbook

Owner: Platform team. Pager tool: PagerDuty.

## Rotation

- Each on-call shift lasts **one week**, Monday 10:00 to Monday 10:00 (Tel Aviv time).
- Every backend engineer joins the rotation after **3 months** at the company.
- On-call engineers get an extra **$300 per week** and one day off after a week with a night page.

## Severity levels

| Level | Meaning | Response time |
|---|---|---|
| SEV1 | Customers cannot plan or track shipments | 15 minutes, 24/7 |
| SEV2 | A major feature is broken or very slow | 1 hour, 24/7 |
| SEV3 | Minor bug, a workaround exists | Next business day |

## When you get paged

1. Acknowledge the page in PagerDuty within the response time.
2. Open an incident channel in Slack: `/incident new`. This creates `#inc-<date>-<name>`.
3. For SEV1, page the **incident commander** on duty and post on the status page within 30 minutes.
4. Fix or mitigate first. Rolling back the last deploy in Argo CD is usually the fastest fix.
5. Write a short update in the incident channel every 30 minutes.

## After the incident

Every SEV1 and SEV2 needs a **blameless postmortem** within **5 business days**. Use the Notion template "Postmortem". Action items go into Linear with the label `postmortem`.

## Escalation

If you are stuck for more than 30 minutes, escalate to the secondary on-call. If they don't answer within 15 minutes, call the Head of Platform, Dana Mizrahi.
