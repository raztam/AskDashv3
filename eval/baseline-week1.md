# Search mode comparison: baseline-week1

Chat model `gemma4` (temperature 0.1), embeddings `nomic-embed-text`, chunk size 800/150, top-k 4, RRF k 60, 16 questions from data/sample-questions.md.

| Mode | Answers correct | Hit@1 | Hit@k | MRR | Avg retrieval | Avg total |
|---|---|---|---|---|---|---|
| hybrid | 15/16 | 13/15 | 15/15 | 0.933 | 0.03s | 1.8s |
| semantic | 14/16 | 14/15 | 14/15 | 0.933 | 0.03s | 1.3s |
| keyword | 15/16 | 13/15 | 15/15 | 0.911 | 0.00s | 1.4s |
| no-rag | 2/16 | - | - | - | 0.00s | 5.8s |

## Per question

Retrieval rank of the expected document (- = not found in top-k), then ✓/✗ for the answer.

| # | Question | hybrid | semantic | keyword | no-rag |
|---|---|---|---|---|---|
| 1 | How many PTO days do I get? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 2 | How many unused vacation days can I carry over? | 2 ✗ | 1 ✗ | 1 ✗ | ✗ |
| 3 | What's the hotel limit in London? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 4 | How long do I have to submit an expense? | 1 ✓ | 1 ✓ | 3 ✓ | ✓ |
| 5 | What's the yearly learning budget? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 6 | What do I need to set up on my first day? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 7 | How fast must I respond to a SEV1 page? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 8 | When is a postmortem due? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 9 | What's the minimum password length? | 1 ✓ | 1 ✓ | 3 ✓ | ✓ |
| 10 | Where is EU customer data stored? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 11 | When is the security training deadline? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 12 | What happens if I click a phishing simulation link? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 13 | How long is the free trial? | 2 ✓ | - ✗ | 1 ✓ | ✗ |
| 14 | Who owns the rust optimizer migration? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 15 | Who do I escalate to if the secondary on-call doesn't answer? | 1 ✓ | 1 ✓ | 1 ✓ | ✗ |
| 16 | What's the dog policy in the office? | ✓ | ✓ | ✓ | ✗ |
