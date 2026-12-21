"""Run every sample question through every search mode and score the results.

    uv run python scripts/compare_modes.py [label]

Writes eval/<label>.md (a readable report) and eval/<label>.json (every answer
and retrieved chunk, for comparing runs later). The label defaults to
"baseline".

Two scores per question:
  retrieval  rank of the first chunk from the expected document in the top-k
             (hit@k and MRR). Not scored for no-RAG or the "not in the docs"
             question.
  answer     every expected fact appears in the answer (a regex check: crude,
             so read the answers in the JSON before trusting a score).

To compare another pipeline (e.g. LangChain), keep QUESTIONS as they are and
change retrieve() and generate() to call it.
"""

import json
import re
import sys
import time
from pathlib import Path

from askdash import answer, config, hybrid, store

TOP_K = config.TOP_K
MODES = ["hybrid", "semantic", "keyword", "no-rag"]
OUT_DIR = Path(__file__).resolve().parents[1] / "eval"

# From data/sample-questions.md.
# sources: any of these documents counts as a retrieval hit ([] = not in the docs).
# facts: regexes that must ALL match the answer (case-insensitive).
QUESTIONS = [
    ("How many PTO days do I get?", ["employee-handbook"], [r"\b22\b", r"\b25\b"]),
    ("How many unused vacation days can I carry over?", ["employee-handbook"],
     [r"\b5\b|\bfive\b", r"march 31"]),
    ("What's the hotel limit in London?", ["expense-policy"], [r"\$?300"]),
    ("How long do I have to submit an expense?", ["expense-policy"], [r"\b30\b|thirty"]),
    ("What's the yearly learning budget?", ["expense-policy"], [r"1,?200"]),
    ("What do I need to set up on my first day?", ["onboarding-guide"], [r"okta"]),
    ("How fast must I respond to a SEV1 page?", ["oncall-runbook"], [r"15 min"]),
    ("When is a postmortem due?", ["oncall-runbook"], [r"5 business days|five business days"]),
    ("What's the minimum password length?", ["it-security-policy"], [r"\b14\b"]),
    ("Where is EU customer data stored?", ["product-faq"], [r"eu-central-1|frankfurt"]),
    ("When is the security training deadline?", ["security-training.pdf"], [r"june 30"]),
    ("What happens if I click a phishing simulation link?", ["security-training.pdf"],
     [r"retake|redo|repeat", r"7 days|seven days"]),
    ("How long is the free trial?", ["product-faq", "meeting-notes"], [r"\b14\b", r"\b21\b"]),
    ("Who owns the rust optimizer migration?", ["meeting-notes"], [r"yoav"]),
    ("Who do I escalate to if the secondary on-call doesn't answer?", ["oncall-runbook"],
     [r"dana"]),
    ("What's the dog policy in the office?", [],
     [r"don'?t know|do not know|not (?:mention|cover|contain|includ|specif|provid|address)|no information"]),
]


def retrieve(question, mode, vectors, chunks):
    return hybrid.search(question, vectors, chunks, mode=mode, top_k=TOP_K)


def generate(question, mode, hits):
    if mode == "no-rag":
        return answer.answer_without_context(question), []
    return answer.answer_question(question, hits)


def first_hit_rank(hits, sources):
    for rank, (chunk, _score) in enumerate(hits, start=1):
        if any(s in chunk["source"] for s in sources):
            return rank
    return None


def main() -> None:
    label = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    vectors, chunks = store.load_index(config.INDEX_DIR)
    results = []

    for qi, (question, sources, facts) in enumerate(QUESTIONS, start=1):
        for mode in MODES:
            start = time.perf_counter()
            hits = [] if mode == "no-rag" else retrieve(question, mode, vectors, chunks)
            retrieval_s = time.perf_counter() - start
            text, cited = generate(question, mode, hits)
            total_s = time.perf_counter() - start

            scored = mode != "no-rag" and bool(sources)
            rank = first_hit_rank(hits, sources) if scored else None
            missing = [f for f in facts if not re.search(f, text, re.IGNORECASE)]
            results.append({
                "q": qi, "question": question, "mode": mode,
                "rank": rank, "retrieval_scored": scored,
                "correct": not missing, "missing_facts": missing,
                "answer": text,
                "retrieved": [{"source": c["source"], "page": c.get("page"),
                               "score": round(s, 4)} for c, s in hits],
                "cited": [c["source"] for c in cited],
                "retrieval_s": round(retrieval_s, 3), "total_s": round(total_s, 2),
            })
            print(f"q{qi:<2} {mode:8} rank={rank or '-':<4} "
                  f"correct={not missing!s:5} {total_s:5.1f}s", flush=True)

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / f"{label}.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / f"{label}.md").write_text(report(label, results), encoding="utf-8")
    print(f"\nWrote {OUT_DIR / label}.md and .json")


def report(label, results):
    lines = [
        f"# Search mode comparison: {label}",
        "",
        f"Chat model `{config.CHAT_MODEL}` (temperature {config.CHAT_TEMPERATURE}), "
        f"embeddings `{config.EMBED_MODEL}`, chunk size {config.CHUNK_SIZE}/"
        f"{config.CHUNK_OVERLAP}, top-k {TOP_K}, RRF k {config.RRF_K}, "
        f"{len(QUESTIONS)} questions from data/sample-questions.md.",
        "",
        "| Mode | Answers correct | Hit@1 | Hit@k | MRR | Avg retrieval | Avg total |",
        "|---|---|---|---|---|---|---|",
    ]
    for mode in MODES:
        rows = [r for r in results if r["mode"] == mode]
        ranked = [r for r in rows if r["retrieval_scored"]]
        correct = sum(r["correct"] for r in rows)
        if ranked:
            hit1 = sum(r["rank"] == 1 for r in ranked)
            hitk = sum(r["rank"] is not None for r in ranked)
            mrr = sum(1 / r["rank"] for r in ranked if r["rank"]) / len(ranked)
            retr = f"{hit1}/{len(ranked)} | {hitk}/{len(ranked)} | {mrr:.3f}"
        else:
            retr = "- | - | -"
        avg_r = sum(r["retrieval_s"] for r in rows) / len(rows)
        avg_t = sum(r["total_s"] for r in rows) / len(rows)
        lines.append(f"| {mode} | {correct}/{len(rows)} | {retr} | "
                     f"{avg_r:.2f}s | {avg_t:.1f}s |")

    lines += ["", "## Per question", "",
              "Retrieval rank of the expected document (- = not found in top-k), "
              "then ✓/✗ for the answer.", "",
              "| # | Question | " + " | ".join(MODES) + " |",
              "|---|---|" + "---|" * len(MODES)]
    for qi, (question, _s, _f) in enumerate(QUESTIONS, start=1):
        cells = []
        for mode in MODES:
            r = next(r for r in results if r["q"] == qi and r["mode"] == mode)
            mark = "✓" if r["correct"] else "✗"
            cells.append(f"{r['rank'] or '-'} {mark}" if r["retrieval_scored"] else mark)
        lines.append(f"| {qi} | {question} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
