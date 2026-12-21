# Customer Support Playbook

Owner: Customer Success (Austin). Tickets in Zendesk, bugs in Linear.

## Response targets

| Plan | First response | Channels |
|---|---|---|
| Starter | 2 business days | Email |
| Growth | 8 business hours | Email, chat |
| Enterprise | 1 hour for SEV1, 4 hours otherwise | Email, chat, phone, dedicated manager |

## Refunds

- Monthly plans: no refunds. The customer can cancel at any time and keeps access until the end of the month.
- Annual plans: full refund within the first **30 days** of the contract. After that there is no refund, but Enterprise customers can ask their account manager for a pro-rated credit.
- Refunds over $5,000 need approval from the VP of Customer Success.

## Trial accounts

Trial accounts get email support only, whatever plan they are trying. Any agent can extend a trial once, by up to 7 days, with the "Extend trial" macro in Zendesk.

## Escalating to engineering

1. Reproduce the problem and get the request_id from the API error.
2. Open a Linear issue with the label `customer-reported` and link the Zendesk ticket.
3. If customers can't plan or track shipments, it's a SEV1: also post in #incidents so on-call gets paged.

## Tone

Never promise a fix date. Say what we know, what we are doing, and when the next update will come.
