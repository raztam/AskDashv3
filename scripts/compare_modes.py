"""Run every sample question through every search mode and score the results.

    uv run python scripts/compare_modes.py [label] [--retrieval-only]

Writes eval/<label>.md (a readable report) and eval/<label>.json (every answer
and retrieved chunk, for comparing runs later). The label defaults to
"baseline". --retrieval-only skips the LLM: it scores search alone, in seconds.

Retrieval is scored per chunk. A chunk is relevant when its text matches the
question's `evidence` regex, i.e. it contains the answer. Labelling by text,
not by chunk number, keeps the labels valid when chunking changes.
  MAP@K   mean over questions of average precision in the top K
          (see askdash/metrics.py): rewards ranking ALL relevant chunks high
  MRR     mean of 1 / rank of the first relevant chunk
  Hit@1   first result is relevant;  Hit@K: any relevant chunk in the top K
The "not in the docs" question has no relevant chunks, so it isn't in these.

Answers are scored by checking that every expected fact appears in the answer
(a regex check: crude, so read the answers in the JSON before trusting one).

The questions and their relevance labels are in eval_questions.py.

To compare another pipeline, keep the questions as they are and change the
adapters load(), retrieve() and generate() to call it. The LangChain pipeline
doesn't return scores, so "score" is null in its JSON.
"""

import json
import re
import sys
import time
from pathlib import Path

from askdash import answer, config, hybrid, store
from askdash.metrics import average_precision, mean, reciprocal_rank
from eval_questions import QUESTIONS

TOP_K = config.TOP_K
SEARCH_MODES = ["hybrid", "semantic", "keyword"]
OUT_DIR = Path(__file__).resolve().parents[1] / "eval"

# --- Pipeline adapters: the only part that depends on how AskDash is built.
# The rest of the script works on plain chunk dicts {"text", "source", "page"}.

def load():
    """Returns (anything retrieve() needs, every chunk in the index as a dict)."""
    vector_store = store.load_index(config.INDEX_DIR)
    retrievers = {m: hybrid.build_retriever(m, vector_store, top_k=TOP_K) for m in SEARCH_MODES}
    return retrievers, [as_chunk(d) for d in store.all_chunks(vector_store)]


def retrieve(question, mode, index):
    """Returns [(chunk dict, score or None)], best first."""
    retrievers, _ = index
    return [(as_chunk(d), None) for d in retrievers[mode].invoke(question)]


def generate(question, mode, hits):
    """Returns (answer text, cited chunk dicts)."""
    if mode == "no-rag":
        return answer.answer_without_context(question), []
    text, cited = answer.answer_question(question, [c["doc"] for c, _ in hits])
    return text, [as_chunk(d) for d in cited]


def as_chunk(doc):
    # LangChain Document -> the dict the scoring code uses (keeping the Document).
    return {"text": doc.page_content, "source": doc.metadata["source"],
            "page": doc.metadata.get("page"), "doc": doc}


def is_relevant(chunk, evidence):
    return evidence is not None and re.search(evidence, chunk["text"], re.IGNORECASE) is not None


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    retrieval_only = "--retrieval-only" in sys.argv
    label = args[0] if args else "baseline"
    modes = SEARCH_MODES if retrieval_only else SEARCH_MODES + ["no-rag"]

    index = load()
    all_chunks = index[1]
    # How many chunks in the whole index hold each answer: AP's denominator.
    for item in QUESTIONS:
        item["total_relevant"] = sum(is_relevant(c, item["evidence"]) for c in all_chunks)
        if item["evidence"] and not item["total_relevant"]:
            sys.exit(f"error: no chunk matches the evidence for {item['q']!r}")

    results = []
    for qi, item in enumerate(QUESTIONS, start=1):
        for mode in modes:
            start = time.perf_counter()
            hits = [] if mode == "no-rag" else retrieve(item["q"], mode, index)
            retrieval_s = time.perf_counter() - start
            flags = [is_relevant(c, item["evidence"]) for c, _ in hits]

            row = {"q": qi, "question": item["q"], "mode": mode,
                   "total_relevant": item["total_relevant"],
                   "retrieved": [{"source": c["source"], "page": c.get("page"),
                                  "score": None if s is None else round(s, 4), "relevant": f}
                                 for (c, s), f in zip(hits, flags)],
                   "retrieval_s": round(retrieval_s, 3)}
            if mode != "no-rag" and item["total_relevant"]:
                row["ap"] = average_precision(flags, item["total_relevant"], TOP_K)
                row["rr"] = reciprocal_rank(flags)
                row["first_relevant"] = flags.index(True) + 1 if any(flags) else None

            if not retrieval_only:
                text, cited = generate(item["q"], mode, hits)
                missing = [f for f in item["facts"] if not re.search(f, text, re.IGNORECASE)]
                row.update({"correct": not missing, "missing_facts": missing,
                            "answer": text, "cited": [c["source"] for c in cited],
                            "total_s": round(time.perf_counter() - start, 2)})

            results.append(row)
            print(f"q{qi:<2} {mode:8} AP={row.get('ap', '-')!s:5.5} "
                  f"correct={row.get('correct', '-')!s:5}", flush=True)

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / f"{label}.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / f"{label}.md").write_text(
        report(label, results, modes, retrieval_only), encoding="utf-8")
    print(f"\nWrote {OUT_DIR / label}.md and .json")


def report(label, results, modes, retrieval_only):
    scored_q = sum(1 for q in QUESTIONS if q["total_relevant"])
    lines = [
        f"# Search mode comparison: {label}",
        "",
        f"Chat model `{config.CHAT_MODEL}` (temperature {config.CHAT_TEMPERATURE}), "
        f"embeddings `{config.EMBED_MODEL}`, chunk size {config.CHUNK_SIZE}/"
        f"{config.CHUNK_OVERLAP}, K = top-k = {TOP_K}, RRF k {config.RRF_K}. "
        f"{len(QUESTIONS)} questions (scripts/eval_questions.py); retrieval metrics "
        f"over the {scored_q} whose answer is in the docs.",
    ]
    for level in ["all", "easy", "hard"]:
        qs = {i for i, q in enumerate(QUESTIONS, 1) if level in ("all", q["level"])}
        lines += ["", f"## {level.capitalize()} questions ({len(qs)})", ""]
        lines += summary_table([r for r in results if r["q"] in qs], modes, retrieval_only)

    lines += ["", "## Per question", "",
              f"AP@{TOP_K}, with the relevant ranks in the top {TOP_K} "
              "(e.g. `1,3`; `-` = none found). "
              + ("" if retrieval_only else "Then ✓/✗ for the answer."),
              "",
              "| # | Level | Kind | Question | Relevant chunks | " + " | ".join(modes) + " |",
              "|---|---|---|---|---|" + "---|" * len(modes)]
    for qi, item in enumerate(QUESTIONS, start=1):
        cells = []
        for mode in modes:
            r = next(r for r in results if r["q"] == qi and r["mode"] == mode)
            mark = "" if retrieval_only else (" ✓" if r["correct"] else " ✗")
            if "ap" in r:
                ranks = ",".join(str(i) for i, c in enumerate(r["retrieved"], 1)
                                 if c["relevant"]) or "-"
                cells.append(f"{r['ap']:.2f} ({ranks}){mark}")
            else:
                cells.append(mark.strip() or "-")
        lines.append(f"| {qi} | {item['level']} | {item['kind']} | {item['q']} | "
                     f"{item['total_relevant']} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def summary_table(results, modes, retrieval_only):
    lines = [f"| Mode | MAP@{TOP_K} | MRR | Hit@1 | Hit@{TOP_K} | Answers correct | Avg retrieval | Avg total |",
             "|---|---|---|---|---|---|---|---|"]
    for mode in modes:
        rows = [r for r in results if r["mode"] == mode]
        ranked = [r for r in rows if "ap" in r]
        if ranked:
            hit1 = sum(r["first_relevant"] == 1 for r in ranked)
            hitk = sum(r["first_relevant"] is not None for r in ranked)
            retr = (f"{mean([r['ap'] for r in ranked]):.3f} | "
                    f"{mean([r['rr'] for r in ranked]):.3f} | "
                    f"{hit1}/{len(ranked)} | {hitk}/{len(ranked)}")
        else:
            retr = "- | - | - | -"
        if retrieval_only:
            ans, total = "-", "-"
        else:
            ans = f"{sum(r['correct'] for r in rows)}/{len(rows)}"
            total = f"{mean([r['total_s'] for r in rows]):.1f}s"
        lines.append(f"| {mode} | {retr} | {ans} | "
                     f"{mean([r['retrieval_s'] for r in rows]):.2f}s | {total} |")
    return lines


if __name__ == "__main__":
    main()
