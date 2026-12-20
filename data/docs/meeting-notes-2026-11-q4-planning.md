# Q4 planning sync, notes (Nov 12, 2026)

Attendees: Dana M., Yoav K., Lena S., Marcus T., Noa B.
Note taker: Noa

## decisions
- moving the route optimizer from the old python service to the new rust one, target Jan 15 2027. Yoav owns it
- we are NOT doing the mobile redesign this quarter, pushed to Q1
- free trial goes from 14 to 21 days starting Jan 1 (marketing asked for it). Lena to update the pricing page + FAQ

## discussion
- latency on eta predictions is bad in Berlin region, p95 around 1.8s, target is under 800ms. Marcus thinks it's the db, Dana thinks it's the model. need data before deciding
- on-call: too many SEV3 pages at night. agreed SEV3 should never page at night, Marcus to change PagerDuty rules
- hiring: 2 backend roles open in Berlin, 1 data scientist in TLV

## action items
- [ ] Yoav: rust optimizer migration plan doc by Nov 26
- [ ] Lena: pricing page + FAQ for 21-day trial
- [ ] Marcus: PagerDuty rules for SEV3, profile ETA latency
- [ ] Dana: budget ask for 2 extra GPUs
