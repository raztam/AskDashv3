"""Step 5: Answer. Build a prompt from the retrieved chunks and ask the local LLM.

The answer chain is LangChain's usual pipe: prompt template | chat model |
string output parser. The chunks go into the prompt numbered [1], [2], ...
and the model is told to cite them. Afterwards the citations are renumbered
so the sources list only holds chunks the model actually cited, numbered in
the order they first appear in the answer.
"""

import re

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from askdash import config

SYSTEM_PROMPT = """\
You answer questions about a company's internal documents.
Use ONLY the numbered sources you are given. Do not use outside knowledge.
After every fact, cite the source it came from in square brackets, like [1] or [2][3].
If the sources disagree, say so and cite both.
If the sources don't contain the answer, say "I don't know based on the documents." \
and nothing else.
Keep the answer short and direct."""

_llm = ChatOllama(
    model=config.CHAT_MODEL,
    base_url=config.OLLAMA_HOST,
    temperature=config.CHAT_TEMPERATURE,
    reasoning=config.CHAT_THINK,
)

_rag_chain = (
    ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Sources:\n\n{sources}\n\nQuestion: {question}"),
    ])
    | _llm
    | StrOutputParser()
)

# No documents and no system prompt: what the model says on its own.
_bare_chain = _llm | StrOutputParser()

_CITATION = re.compile(r"\[(\d+)\]")


def answer_question(question: str, docs: list[Document]) -> tuple[str, list[Document]]:
    """Ask the LLM, using the retrieved chunks. Returns (answer, cited chunks)."""
    if not docs:
        return "I don't know based on the documents.", []
    text = _rag_chain.invoke({"question": question, "sources": format_sources(docs)})
    return renumber_citations(text.strip(), docs)


def answer_without_context(question: str) -> str:
    """The baseline: the bare question, to compare with the RAG answer."""
    return _bare_chain.invoke(question).strip()


def format_sources(docs: list[Document]) -> str:
    """Number each chunk and say where it came from."""
    parts = []
    for i, doc in enumerate(docs, start=1):
        where = doc.metadata["source"]
        if doc.metadata.get("page"):
            where += f", page {doc.metadata['page']}"
        parts.append(f"[{i}] ({where})\n{doc.page_content}")
    return "\n\n".join(parts)


def renumber_citations(answer: str, docs: list[Document]) -> tuple[str, list[Document]]:
    """Keep only cited chunks, renumbered 1, 2, ... in order of first citation.

    Citations of numbers that weren't in the prompt (the model made them up)
    are removed from the answer.
    """
    new_number: dict[int, int] = {}  # number in the prompt -> number shown
    cited: list[Document] = []

    def replace(match: re.Match) -> str:
        old = int(match.group(1))
        if not 1 <= old <= len(docs):
            return ""  # a source that doesn't exist
        if old not in new_number:
            cited.append(docs[old - 1])
            new_number[old] = len(cited)
        return f"[{new_number[old]}]"

    return _CITATION.sub(replace, answer), cited
