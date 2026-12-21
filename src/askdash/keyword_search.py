"""Keyword search with BM25, as a LangChain retriever.

BM25 scores a chunk higher when it contains the question's words, more so for
rare words (in few chunks) than common ones, and with diminishing returns
when a word repeats. It finds exact terms that embeddings can blur, such as
"free trial" vs "security training", names, and error codes.

LangChain's own BM25Retriever lives in langchain-community, which is being
retired, and it splits text on spaces only ("LF-4031." and "lf-4031" don't
match) and returns chunks that share no words with the question. This one
wraps bm25s: lowercases, splits on words, drops English stopwords, and
leaves out chunks that score 0.
"""

from typing import Any

import bm25s
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import PrivateAttr


class BM25Retriever(BaseRetriever):
    """Returns up to k chunks ranked by BM25, best first."""

    docs: list[Document]
    k: int = 4
    _bm25: Any = PrivateAttr()

    def model_post_init(self, context: Any) -> None:
        # Build the index once, when the retriever is created.
        self._bm25 = bm25s.BM25()
        self._bm25.index(_tokenize([d.page_content for d in self.docs]), show_progress=False)

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        if not self.docs:
            return []
        ids, scores = self._bm25.retrieve(
            _tokenize([query]), k=min(self.k, len(self.docs)), show_progress=False
        )
        return [self.docs[i] for i, score in zip(ids[0], scores[0]) if score > 0]


def _tokenize(texts: list[str]) -> list[list[str]]:
    # return_ids=False gives plain words: token ids would be numbered
    # separately for the question and the chunks, and wouldn't match.
    return bm25s.tokenize(texts, stopwords="en", return_ids=False, show_progress=False)
