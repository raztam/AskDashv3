"""Step 5: Answer. Build a prompt from the top chunks and ask the local LLM.

The retrieved chunks go into the prompt numbered [1], [2], ... and the model is
told to cite them. Afterwards the citations are renumbered so that the sources
list only holds chunks the model actually cited, numbered in the order they
first appear in the answer.
"""

import re

import ollama

from askdash import config

SYSTEM_PROMPT = """\
You answer questions about a company's internal documents.
Use ONLY the numbered sources you are given. Do not use outside knowledge.
After every fact, cite the source it came from in square brackets, like [1] or [2][3].
If the sources disagree, say so and cite both.
If the sources don't contain the answer, say "I don't know based on the documents." \
and nothing else.
Keep the answer short and direct."""

_client = ollama.Client(host=config.OLLAMA_HOST)

_CITATION = re.compile(r"\[(\d+)\]")


def answer_question(
    question: str, hits: list[tuple[dict, float]]
) -> tuple[str, list[dict]]:
    """Ask the LLM, using the retrieved chunks. Returns (answer, cited chunks)."""
    chunks = [chunk for chunk, _score in hits]
    if not chunks:
        return "I don't know based on the documents.", []

    answer = _chat([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_prompt(question, chunks)},
    ])
    return renumber_citations(answer, chunks)


def answer_without_context(question: str) -> str:
    """Ask the LLM the bare question: no documents, no system prompt.

    This is the baseline: what the model says on its own, to compare with
    the answer it gives once retrieval hands it the documents.
    """
    return _chat([{"role": "user", "content": question}])


def _chat(messages: list[dict]) -> str:
    try:
        response = _client.chat(
            model=config.CHAT_MODEL,
            messages=messages,
            think=config.CHAT_THINK,
            options={"temperature": config.CHAT_TEMPERATURE},
        )
    except ollama.ResponseError as e:
        if e.status_code == 404:
            raise SystemExit(
                f"error: chat model {config.CHAT_MODEL!r} not found. "
                f"Run: ollama pull {config.CHAT_MODEL}"
            ) from e
        raise
    except ConnectionError as e:
        raise SystemExit(
            f"error: can't reach Ollama at {config.OLLAMA_HOST}. Is it running?"
        ) from e
    return response.message.content.strip()


def build_prompt(question: str, chunks: list[dict]) -> str:
    """Number each chunk and put the question after them."""
    parts = []
    for i, chunk in enumerate(chunks, start=1):
        where = chunk["source"]
        if chunk.get("page"):
            where += f", page {chunk['page']}"
        parts.append(f"[{i}] ({where})\n{chunk['text']}")
    sources = "\n\n".join(parts)
    return f"Sources:\n\n{sources}\n\nQuestion: {question}"


def renumber_citations(answer: str, chunks: list[dict]) -> tuple[str, list[dict]]:
    """Keep only cited chunks, renumbered 1, 2, ... in order of first citation.

    Citations of numbers that weren't in the prompt (the model made them up)
    are removed from the answer.
    """
    new_number: dict[int, int] = {}  # number in the prompt -> number shown
    cited: list[dict] = []

    def replace(match: re.Match) -> str:
        old = int(match.group(1))
        if not 1 <= old <= len(chunks):
            return ""  # a source that doesn't exist
        if old not in new_number:
            cited.append(chunks[old - 1])
            new_number[old] = len(cited)
        return f"[{new_number[old]}]"

    return _CITATION.sub(replace, answer), cited
