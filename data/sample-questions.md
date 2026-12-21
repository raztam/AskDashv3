# Sample questions to test Ask Dash

Kept outside `docs/` so it isn't indexed. Each question lists the document that holds the answer.
Later (week 3) this becomes the start of your golden eval set.

| # | Question | Answer | Source |
|---|---|---|---|
| 1 | How many PTO days do I get? | 22, or 25 after 3 years | employee-handbook.md |
| 2 | How many unused vacation days can I carry over? | 5, they expire March 31 | employee-handbook.md |
| 3 | What's the hotel limit in London? | $300 per night | expense-policy.md |
| 4 | How long do I have to submit an expense? | 30 days | expense-policy.md |
| 5 | What's the yearly learning budget? | $1,200 | expense-policy.md |
| 6 | What do I need to set up on my first day? | Okta with 2FA (Okta Verify) | onboarding-guide.md |
| 7 | How fast must I respond to a SEV1 page? | 15 minutes, 24/7 | oncall-runbook.md |
| 8 | When is a postmortem due? | Within 5 business days for SEV1/SEV2 | oncall-runbook.md |
| 9 | What's the minimum password length? | 14 characters | it-security-policy.md |
| 10 | Where is EU customer data stored? | AWS eu-central-1 (Frankfurt) | product-faq.md |
| 11 | When is the security training deadline? | June 30 (new hires: 14 days) | security-training.pdf, page 1 |
| 12 | What happens if I click a phishing simulation link? | Retake the 10-minute module within 7 days | security-training.pdf, page 2 |

## Tricky ones (worth trying on purpose)

| # | Question | Why it's tricky |
|---|---|---|
| 13 | How long is the free trial? | product-faq says 14 days, but the Q4 meeting notes say 21 days from Jan 1. Conflicting sources. |
| 14 | Who owns the rust optimizer migration? | Answer (Yoav) is only in messy meeting notes. |
| 15 | Who do I escalate to if the secondary on-call doesn't answer? | Detail at the end of a long doc (Dana Mizrahi). |
| 16 | What's the dog policy in the office? | Not in any document. A good RAG should say it doesn't know. |

Since more documents were added, 13 also has the all-hands transcript (the 21-day trial moved to Feb 1), 14 has the December eng-leads notes, and 3 and 4 have a superseded 2025 travel policy with other numbers.

## Hard questions

Each targets a specific way retrieval or answering fails. The machine-readable version, with the regexes that mark relevant chunks and correct answers, is `scripts/eval_questions.py`.

| # | Kind | Question | Answer | Source(s) |
|---|---|---|---|---|
| 17 | paraphrase | How long do we hold on to the record of where each truck drove? | 13 months (Enterprise can extend to 36) | data-retention-policy.md, product-faq.md |
| 18 | paraphrase | Can I expense a bottle of wine at a client dinner? | No: alcohol only at VP-approved team events | expense-policy.md |
| 19 | paraphrase | I'm getting called up to the army for three weeks. Will I still get paid, and do I get anything after? | Full salary; 2 extra days off (more than 14 days in a row) | tel-aviv-office-guide.md |
| 20 | exact code | What does error LF-4031 mean? | Valid key, but the plan doesn't include the endpoint | api-error-codes.md |
| 21 | exact code | A client gets LF-4290. How long should it wait before retrying? | The seconds in the `Retry-After` header | api-error-codes.md |
| 22 | multi-hop | A customer gets LF-4031 when calling live re-planning. Which plan do they need, and what does it cost per vehicle? | Growth, $39 per vehicle per month | api-error-codes.md + product-faq.md |
| 23 | multi-hop | Who was the on-call engineer during the September 2026 ETA outage, and what project do they own? | Yoav Katz; the rust route optimizer migration | postmortem + meeting notes |
| 24 | multi-hop + time | From February 2027, who do I call if the secondary on-call doesn't answer? | Omer Levi (new Head of Platform from Jan 1) | oncall-runbook.md + all-hands transcript |
| 25 | updated fact | When does the 21-day free trial start? | February 1 (moved from January 1) | all-hands transcript, Nov meeting notes |
| 26 | updated fact | What's the current target date for the rust optimizer migration? | Feb 15, 2027 (was Jan 15) | Dec eng-leads notes, Nov meeting notes |
| 27 | updated fact | Does conference travel come out of my learning budget? | No, from the travel budget; the ticket is still learning budget | all-hands transcript, expense-policy.md |
| 28 | outdated doc | What's the hotel limit in Berlin? | $220 per night (the 2025 policy said $180) | expense-policy.md |
| 29 | outdated doc | Can I fly premium economy on a 9-hour flight? | Yes, for flights longer than 6 hours (2025 policy: economy only) | expense-policy.md |
| 30 | arithmetic | How much can I spend on hotels for a 3-night trip to Zurich? | $900 (3 × $300) | expense-policy.md |
| 31 | deep detail | What was the root cause of the September 2026 ETA outage? | Redis memory limit lowered from 8 GB to 2 GB by a config change | incident postmortem |
| 32 | deep detail | How long were EU customers without ETAs during the September outage? | 2 hours 17 minutes | incident postmortem |
| 33 | multi-hop | Which action items from the September ETA outage are not done yet? | CI diff check for values files (Yoav), runbook checklist item (Noa) | postmortem + Dec eng-leads notes |
| 34 | exception | I'm a manager. Do I get a referral bonus for hiring someone into my own team? | No | hiring-process.md |
| 35 | table lookup | What's the referral bonus for a Tel Aviv hire, and when is it paid? | ₪10,000, after the hire passes 3 months | hiring-process.md |
| 36 | exception | A driver asked us to delete their data. Do we delete their proof-of-delivery photos? | No: kept 7 years by law, the driver's name is removed | data-retention-policy.md |
| 37 | not in docs | How many vacation days do interns get? | Not in the docs (the handbook only covers full-time employees) | none |
| 38 | not in docs | What is the stock option vesting schedule? | Not in the docs | none |
