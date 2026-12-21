"""Step 4: Store. Keep the chunks and their vectors in Postgres with pgvector.

Each embedding model gets its own table, e.g. chunks_nomic_embed_text:

    langchain_id        UUID primary key
    content             TEXT          the chunk text
    embedding           vector(768)   pgvector column
    source              TEXT          e.g. "expense-policy.md"
    page                INTEGER       PDF page, or NULL
    langchain_metadata  JSON          any other metadata

source and page are real columns, so you can query them with plain SQL
(`SELECT source, count(*) FROM chunks_nomic_embed_text GROUP BY source`).

Vectors from different models live in different spaces and can't be
compared, so a table per model means a question can never be searched
against vectors from another model: changing EMBED_MODEL needs a new index.

Search is cosine distance (pgvector's <=> operator). An HNSW index makes it
fast on large tables by searching approximately: it walks a graph of
neighbouring vectors instead of comparing against every row.
"""

import re
from functools import cache

from langchain_core.documents import Document
from langchain_postgres import Column, PGEngine, PGVectorStore
from langchain_postgres.v2.indexes import HNSWIndex

from askdash import config
from askdash.embedder import get_embeddings

METADATA_COLUMNS = [Column("source", "TEXT"), Column("page", "INTEGER")]


class IndexNotFoundError(Exception):
    """There's no table for the current embedding model yet."""


def table_name() -> str:
    return "chunks_" + re.sub(r"\W+", "_", config.EMBED_MODEL.lower()).strip("_")


@cache
def _engine() -> PGEngine:
    # One connection pool for the whole process.
    return PGEngine.from_connection_string(url=config.DATABASE_URL)


def build_index(chunks: list[Document]) -> PGVectorStore:
    """Replace the table with these chunks: embed them, insert them, index them."""
    embeddings = get_embeddings()
    vector_size = len(embeddings.embed_query("dimension probe"))

    _engine().init_vectorstore_table(
        table_name=table_name(),
        vector_size=vector_size,
        metadata_columns=METADATA_COLUMNS,
        overwrite_existing=True,  # DROP TABLE and create it again
    )
    store = _open(embeddings)
    store.add_documents(chunks)
    # Build the HNSW index after inserting: building it once is faster than
    # updating it on every insert.
    store.apply_vector_index(HNSWIndex())
    return store


def load_index() -> PGVectorStore:
    """Open the table for the current embedding model."""
    try:
        return _open(get_embeddings())
    except ValueError as e:  # raised when the table doesn't exist
        raise IndexNotFoundError(
            f"no table {table_name()!r} for embedding model {config.EMBED_MODEL!r}"
        ) from e


def _open(embeddings) -> PGVectorStore:
    return PGVectorStore.create_sync(
        engine=_engine(),
        embedding_service=embeddings,
        table_name=table_name(),
        metadata_columns=["source", "page"],
    )


def all_chunks(store: PGVectorStore) -> list[Document]:
    """Every chunk in the table. Keyword search builds its BM25 index from these."""
    rows = store.get(include=["documents", "metadatas"])
    return [
        Document(id=i, page_content=text, metadata=meta)
        for i, text, meta in zip(rows["ids"], rows["documents"], rows["metadatas"])
    ]
