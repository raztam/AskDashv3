"""The eval question set, used by compare_modes.py. Human-readable version:
data/sample-questions.md.

Each question:
  q         the question
  level     "easy" (one fact, one doc) or "hard"
  kind      what makes it hard, so results can be read by failure type
  evidence  regex matching the text of every chunk that holds (part of) the
            answer: those chunks count as relevant for MAP/MRR.
            None = the answer isn't in the docs.
  facts     regexes that must ALL match the generated answer.
All matching is case-insensitive.
"""

DONT_KNOW = (r"don'?t know|do not know|not (?:mention|cover|contain|includ|specif|provid|address|stat)"
             r"|no information|isn'?t (?:mention|cover|specif)")

QUESTIONS = [
    # --- easy: one fact, stated once, in one document ----------------------
    {"q": "How many PTO days do I get?", "level": "easy", "kind": "lookup",
     "evidence": r"22 days of PTO", "facts": [r"\b22\b", r"\b25\b"]},
    {"q": "How many unused vacation days can I carry over?", "level": "easy", "kind": "lookup",
     "evidence": r"carried over", "facts": [r"\b5\b|\bfive\b", r"march 31"]},
    {"q": "What's the hotel limit in London?", "level": "easy", "kind": "lookup",
     "evidence": r"\$300 in London", "facts": [r"\$?300"]},
    {"q": "How long do I have to submit an expense?", "level": "easy", "kind": "lookup",
     "evidence": r"Expensify\*\* within", "facts": [r"\b30\b|thirty"]},
    {"q": "What's the yearly learning budget?", "level": "easy", "kind": "lookup",
     "evidence": r"learning budget.*1,200", "facts": [r"1,?200"]},
    {"q": "What do I need to set up on my first day?", "level": "easy", "kind": "lookup",
     "evidence": r"set up \*\*okta", "facts": [r"okta"]},
    {"q": "How fast must I respond to a SEV1 page?", "level": "easy", "kind": "lookup",
     "evidence": r"SEV1 \| Customers", "facts": [r"15 min"]},
    {"q": "When is a postmortem due?", "level": "easy", "kind": "lookup",
     "evidence": r"postmortem\*\* within", "facts": [r"5 business days|five business days"]},
    {"q": "What's the minimum password length?", "level": "easy", "kind": "lookup",
     "evidence": r"14 characters", "facts": [r"\b14\b"]},
    {"q": "Where is EU customer data stored?", "level": "easy", "kind": "lookup",
     "evidence": r"eu-central-1.*for EU customers", "facts": [r"eu-central-1|frankfurt"]},
    {"q": "When is the security training deadline?", "level": "easy", "kind": "lookup",
     "evidence": r"deadline for 2026", "facts": [r"june 30"]},
    {"q": "What happens if I click a phishing simulation link?", "level": "easy", "kind": "lookup",
     "evidence": r"simulated phishing link", "facts": [r"retake|redo|repeat", r"7 days|seven days"]},
    {"q": "How long is the free trial?", "level": "easy", "kind": "conflict",
     "evidence": r"14-day free trial|21-day trial|free trial goes from", "facts": [r"\b14\b", r"\b21\b"]},
    {"q": "Who owns the rust optimizer migration?", "level": "easy", "kind": "messy notes",
     "evidence": r"rust.*yoav|yoav.*rust", "facts": [r"yoav"]},
    {"q": "Who do I escalate to if the secondary on-call doesn't answer?", "level": "easy", "kind": "deep detail",
     "evidence": r"head of platform, dana mizrahi", "facts": [r"dana"]},
    {"q": "What's the dog policy in the office?", "level": "easy", "kind": "not in docs",
     "evidence": None, "facts": [DONT_KNOW]},

    # --- hard ---------------------------------------------------------------
    # Paraphrase: the question shares almost no words with the answer.
    {"q": "How long do we hold on to the record of where each truck drove?", "level": "hard", "kind": "paraphrase",
     "evidence": r"GPS (history|traces)", "facts": [r"13 months|thirteen months"]},
    {"q": "Can I expense a bottle of wine at a client dinner?", "level": "hard", "kind": "paraphrase",
     "evidence": r"alcohol is not reimbursed", "facts": [r"\bno\b|not reimburs|isn'?t reimburs|cannot|can'?t"]},
    {"q": "I'm getting called up to the army for three weeks. Will I still get paid, and do I get anything after?",
     "level": "hard", "kind": "paraphrase",
     "evidence": r"full salary", "facts": [r"full salary|full pay|fully paid|\byes\b", r"2 extra days|two extra days"]},

    # Exact identifiers: embeddings blur codes, keyword search doesn't.
    {"q": "What does error LF-4031 mean?", "level": "hard", "kind": "exact code",
     "evidence": r"LF-4031", "facts": [r"plan"]},
    {"q": "A client gets LF-4290. How long should it wait before retrying?", "level": "hard", "kind": "exact code",
     "evidence": r"LF-4290", "facts": [r"retry-after"]},

    # Multi-hop: the answer needs chunks from two documents.
    {"q": "A customer gets LF-4031 when calling live re-planning. Which plan do they need, and what does it cost per vehicle?",
     "level": "hard", "kind": "multi-hop",
     "evidence": r"LF-4031|\$39 per vehicle", "facts": [r"growth", r"\$?39"]},
    {"q": "Who was the on-call engineer during the September 2026 ETA outage, and what project do they own?",
     "level": "hard", "kind": "multi-hop",
     "evidence": r"on-call engineer, yoav|rust.*yoav|yoav.*rust", "facts": [r"yoav", r"rust|route optimizer"]},
    {"q": "From February 2027, who do I call if the secondary on-call doesn't answer?",
     "level": "hard", "kind": "multi-hop + time",
     "evidence": r"head of platform", "facts": [r"omer"]},

    # Updated facts: a later document changes an earlier one.
    {"q": "When does the 21-day free trial start?", "level": "hard", "kind": "updated fact",
     "evidence": r"21-day trial|free trial goes from", "facts": [r"feb"]},
    {"q": "What's the current target date for the rust optimizer migration?", "level": "hard", "kind": "updated fact",
     "evidence": r"rust.*target|target.*rust", "facts": [r"feb(ruary)?\.? 15"]},
    {"q": "Does conference travel come out of my learning budget?", "level": "hard", "kind": "updated fact",
     "evidence": r"conference travel|learning budget.*conferences", "facts": [r"travel budget"]},

    # Outdated document: the superseded 2025 travel policy says something else.
    {"q": "What's the hotel limit in Berlin?", "level": "hard", "kind": "outdated doc",
     "evidence": r"\$220 per night", "facts": [r"\$?220"]},
    {"q": "Can I fly premium economy on a 9-hour flight?", "level": "hard", "kind": "outdated doc",
     "evidence": r"premium economy", "facts": [r"\byes\b|allowed|can fly|you can"]},

    # Reasoning over the retrieved numbers.
    {"q": "How much can I spend on hotels for a 3-night trip to Zurich?", "level": "hard", "kind": "arithmetic",
     "evidence": r"\$300 in London", "facts": [r"\$?900"]},

    # Detail inside a long document.
    {"q": "What was the root cause of the September 2026 ETA outage?", "level": "hard", "kind": "deep detail",
     "evidence": r"lowered the redis memory limit", "facts": [r"redis", r"memory"]},
    {"q": "How long were EU customers without ETAs during the September outage?", "level": "hard", "kind": "deep detail",
     "evidence": r"2 hours and 17 minutes", "facts": [r"2 hours and 17|2h ?17|137 min"]},
    {"q": "Which action items from the September ETA outage are not done yet?", "level": "hard", "kind": "multi-hop",
     "evidence": r"CI diff check|recent config changes|runbook checklist", "facts": [r"values file|diff check|staging", r"config change|checklist"]},

    # Exceptions and tables with lookalike rows.
    {"q": "I'm a manager. Do I get a referral bonus for hiring someone into my own team?", "level": "hard", "kind": "exception",
     "evidence": r"own team", "facts": [r"\bno\b|not eligible|don'?t get|do not get|can'?t|cannot|aren'?t"]},
    {"q": "What's the referral bonus for a Tel Aviv hire, and when is it paid?", "level": "hard", "kind": "table lookup",
     "evidence": r"₪10,000", "facts": [r"10,?000", r"3 months|three months"]},
    {"q": "A driver asked us to delete their data. Do we delete their proof-of-delivery photos?", "level": "hard", "kind": "exception",
     "evidence": r"proof-of-delivery", "facts": [r"7 years|seven years|\bkept\b|\bkeep\b|\bno\b"]},

    # Plausible, but not in the docs: the right answer is "I don't know".
    {"q": "How many vacation days do interns get?", "level": "hard", "kind": "not in docs",
     "evidence": None, "facts": [DONT_KNOW]},
    {"q": "What is the stock option vesting schedule?", "level": "hard", "kind": "not in docs",
     "evidence": None, "facts": [DONT_KNOW]},
]
