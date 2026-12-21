# Search mode comparison: baseline-week1-v2

Chat model `gemma4` (temperature 0.1), embeddings `nomic-embed-text`, chunk size 800/150, K = top-k = 4, RRF k 60. 38 questions (scripts/eval_questions.py); retrieval metrics over the 35 whose answer is in the docs.

## All questions (38)

| Mode | MAP@4 | MRR | Hit@1 | Hit@4 | Answers correct | Avg retrieval | Avg total |
|---|---|---|---|---|---|---|---|
| hybrid | 0.746 | 0.810 | 24/35 | 34/35 | 32/38 | 0.02s | 2.0s |
| semantic | 0.710 | 0.776 | 23/35 | 32/35 | 32/38 | 0.03s | 1.7s |
| keyword | 0.714 | 0.774 | 22/35 | 33/35 | 31/38 | 0.01s | 1.7s |
| no-rag | - | - | - | - | 7/38 | 0.00s | 5.9s |

## Easy questions (16)

| Mode | MAP@4 | MRR | Hit@1 | Hit@4 | Answers correct | Avg retrieval | Avg total |
|---|---|---|---|---|---|---|---|
| hybrid | 0.806 | 0.856 | 11/15 | 15/15 | 13/16 | 0.02s | 2.1s |
| semantic | 0.739 | 0.789 | 10/15 | 14/15 | 14/16 | 0.04s | 1.5s |
| keyword | 0.724 | 0.750 | 9/15 | 14/15 | 14/16 | 0.01s | 1.6s |
| no-rag | - | - | - | - | 2/16 | 0.00s | 5.7s |

## Hard questions (22)

| Mode | MAP@4 | MRR | Hit@1 | Hit@4 | Answers correct | Avg retrieval | Avg total |
|---|---|---|---|---|---|---|---|
| hybrid | 0.701 | 0.775 | 13/20 | 19/20 | 19/22 | 0.03s | 1.9s |
| semantic | 0.688 | 0.767 | 13/20 | 18/20 | 18/22 | 0.01s | 1.8s |
| keyword | 0.708 | 0.792 | 13/20 | 19/20 | 17/22 | 0.01s | 1.8s |
| no-rag | - | - | - | - | 5/22 | 0.00s | 6.0s |

## Per question

AP@4, with the relevant ranks in the top 4 (e.g. `1,3`; `-` = none found). Then ✓/✗ for the answer.

| # | Level | Kind | Question | Relevant chunks | hybrid | semantic | keyword | no-rag |
|---|---|---|---|---|---|---|---|---|
| 1 | easy | lookup | How many PTO days do I get? | 1 | 1.00 (1) ✓ | 0.50 (2) ✓ | 0.50 (2) ✓ | ✗ |
| 2 | easy | lookup | How many unused vacation days can I carry over? | 1 | 0.50 (2) ✗ | 0.00 (-) ✗ | 1.00 (1) ✗ | ✗ |
| 3 | easy | lookup | What's the hotel limit in London? | 1 | 0.50 (2) ✓ | 0.50 (2) ✓ | 0.50 (2) ✓ | ✗ |
| 4 | easy | lookup | How long do I have to submit an expense? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 0.50 (2) ✓ | ✗ |
| 5 | easy | lookup | What's the yearly learning budget? | 1 | 0.50 (2) ✓ | 0.50 (2) ✓ | 0.50 (2) ✓ | ✗ |
| 6 | easy | lookup | What do I need to set up on my first day? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 7 | easy | lookup | How fast must I respond to a SEV1 page? | 1 | 0.33 (3) ✓ | 0.33 (3) ✓ | 0.00 (-) ✗ | ✓ |
| 8 | easy | lookup | When is a postmortem due? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 9 | easy | lookup | What's the minimum password length? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 0.25 (4) ✓ | ✓ |
| 10 | easy | lookup | Where is EU customer data stored? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 11 | easy | lookup | When is the security training deadline? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 12 | easy | lookup | What happens if I click a phishing simulation link? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 13 | easy | conflict | How long is the free trial? | 4 | 0.25 (1) ✗ | 0.25 (1) ✗ | 0.60 (1,3,4) ✓ | ✗ |
| 14 | easy | messy notes | Who owns the rust optimizer migration? | 3 | 1.00 (1,2,3) ✓ | 1.00 (1,2,3) ✓ | 1.00 (1,2,3) ✓ | ✗ |
| 15 | easy | deep detail | Who do I escalate to if the secondary on-call doesn't answer? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 16 | easy | not in docs | What's the dog policy in the office? | 0 | ✗ | ✓ | ✓ | ✗ |
| 17 | hard | paraphrase | How long do we hold on to the record of where each truck drove? | 2 | 0.83 (1,3) ✓ | 0.83 (1,3) ✓ | 0.83 (1,3) ✓ | ✗ |
| 18 | hard | paraphrase | Can I expense a bottle of wine at a client dinner? | 1 | 0.00 (-) ✗ | 1.00 (1) ✓ | 0.00 (-) ✗ | ✗ |
| 19 | hard | paraphrase | I'm getting called up to the army for three weeks. Will I still get paid, and do I get anything after? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 0.50 (2) ✓ | ✗ |
| 20 | hard | exact code | What does error LF-4031 mean? | 1 | 0.50 (2) ✓ | 0.50 (2) ✓ | 1.00 (1) ✓ | ✗ |
| 21 | hard | exact code | A client gets LF-4290. How long should it wait before retrying? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 22 | hard | multi-hop | A customer gets LF-4031 when calling live re-planning. Which plan do they need, and what does it cost per vehicle? | 2 | 0.50 (2,4) ✓ | 0.50 (2,4) ✓ | 0.50 (1) ✗ | ✗ |
| 23 | hard | multi-hop | Who was the on-call engineer during the September 2026 ETA outage, and what project do they own? | 4 | 0.25 (2,4) ✗ | 0.48 (2,3,4) ✓ | 0.12 (2) ✗ | ✗ |
| 24 | hard | multi-hop + time | From February 2027, who do I call if the secondary on-call doesn't answer? | 3 | 0.67 (1,2) ✓ | 0.11 (3) ✗ | 0.81 (1,3,4) ✓ | ✗ |
| 25 | hard | updated fact | When does the 21-day free trial start? | 3 | 0.56 (1,3) ✓ | 0.50 (1,4) ✓ | 0.81 (1,3,4) ✓ | ✗ |
| 26 | hard | updated fact | What's the current target date for the rust optimizer migration? | 2 | 0.83 (1,3) ✓ | 1.00 (1,2) ✓ | 0.58 (2,3) ✓ | ✗ |
| 27 | hard | updated fact | Does conference travel come out of my learning budget? | 2 | 1.00 (1,2) ✓ | 0.83 (1,3) ✓ | 1.00 (1,2) ✓ | ✓ |
| 28 | hard | outdated doc | What's the hotel limit in Berlin? | 1 | 0.25 (4) ✓ | 0.00 (-) ✗ | 0.50 (2) ✗ | ✗ |
| 29 | hard | outdated doc | Can I fly premium economy on a 9-hour flight? | 2 | 1.00 (1,2) ✓ | 1.00 (1,2) ✓ | 0.83 (1,3) ✓ | ✓ |
| 30 | hard | arithmetic | How much can I spend on hotels for a 3-night trip to Zurich? | 1 | 0.50 (2) ✗ | 0.50 (2) ✗ | 0.50 (2) ✗ | ✗ |
| 31 | hard | deep detail | What was the root cause of the September 2026 ETA outage? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 32 | hard | deep detail | How long were EU customers without ETAs during the September outage? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✗ |
| 33 | hard | multi-hop | Which action items from the September ETA outage are not done yet? | 2 | 0.12 (4) ✓ | 0.00 (-) ✗ | 0.17 (3) ✓ | ✗ |
| 34 | hard | exception | I'm a manager. Do I get a referral bonus for hiring someone into my own team? | 1 | 1.00 (1) ✓ | 1.00 (1) ✓ | 1.00 (1) ✓ | ✓ |
| 35 | hard | table lookup | What's the referral bonus for a Tel Aviv hire, and when is it paid? | 2 | 1.00 (1,2) ✓ | 0.50 (1) ✓ | 1.00 (1,2) ✓ | ✗ |
| 36 | hard | exception | A driver asked us to delete their data. Do we delete their proof-of-delivery photos? | 2 | 1.00 (1,2) ✓ | 1.00 (1,2) ✓ | 1.00 (1,2) ✓ | ✓ |
| 37 | hard | not in docs | How many vacation days do interns get? | 0 | ✓ | ✓ | ✓ | ✓ |
| 38 | hard | not in docs | What is the stock option vesting schedule? | 0 | ✓ | ✓ | ✓ | ✗ |
