"""Search: build the retriever for a mode. Every mode is a LangChain Runnable
that takes the question and returns a list of Documents, best first.

  semantic  the vector store as a retriever (cosine similarity)
  keyword   BM25 (keyword_search.py)
  hybrid    both, merged by LangChain's EnsembleRetriever with Reciprocal
            Rank Fusion: each chunk scores weight / (RRF_K + rank) in every
            list it appears in. With equal weights that ranks exactly like
            the plain RRF the pre-LangChain version computed.
"""

from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.documents import Document
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_core.vectorstores import InMemoryVectorStore

from askdash import config, store
from askdash.keyword_search import BM25Retriever

MODES = ("hybrid", "semantic", "keyword")


def build_retriever(
    mode: str,
    vector_store: InMemoryVectorStore,
    top_k: int = config.TOP_K,
) -> Runnable[str, list[Document]]:
    if mode == "semantic":
        return vector_store.as_retriever(search_kwargs={"k": top_k})
    if mode == "keyword":
        return BM25Retriever(docs=store.all_chunks(vector_store), k=top_k)
    if mode == "hybrid":
        # Each search hands more than top_k candidates to the fusion step, so
        # a chunk ranked 6th by one search can still win overall.
        n = max(config.SEARCH_CANDIDATES, top_k)
        ensemble = EnsembleRetriever(
            retrievers=[
                vector_store.as_retriever(search_kwargs={"k": n}),
                BM25Retriever(docs=store.all_chunks(vector_store), k=n),
            ],
            weights=[0.5, 0.5],
            c=config.RRF_K,
        )
        # EnsembleRetriever returns every candidate it fused: keep the best top_k.
        return ensemble | RunnableLambda(lambda docs: docs[:top_k])
    raise ValueError(f"unknown search mode {mode!r}, expected one of {MODES}")
