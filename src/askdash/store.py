"""Step 4: Store. Keep the chunks and their vectors on disk.

Uses LangChain's InMemoryVectorStore: it holds every vector in memory and
searches by cosine similarity against all of them, like the numpy version on
the pre-langchain branch did. dump() and load() save it as one JSON file with the texts, metadata and
vectors. A second file records which embedding model made the vectors.

    data/index/vectorstore.json
    data/index/meta.json
"""

import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

from askdash import config
from askdash.embedder import get_embeddings

STORE_FILE = "vectorstore.json"
META_FILE = "meta.json"


def build_vector_store(chunks: list[Document]) -> InMemoryVectorStore:
    """Embed every chunk and put it in a new vector store."""
    return InMemoryVectorStore.from_documents(chunks, embedding=get_embeddings())


def save_index(store: InMemoryVectorStore, index_dir: Path) -> None:
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    store.dump(str(index_dir / STORE_FILE))
    (index_dir / META_FILE).write_text(
        json.dumps({"embed_model": config.EMBED_MODEL}), encoding="utf-8"
    )


def load_index(index_dir: Path) -> InMemoryVectorStore:
    """Read back what save_index wrote. Raises FileNotFoundError if there's none."""
    index_dir = Path(index_dir)
    meta = json.loads((index_dir / META_FILE).read_text(encoding="utf-8"))

    # Vectors from different models live in different spaces: comparing a
    # question embedded by one model with chunks from another gives nonsense.
    if meta["embed_model"] != config.EMBED_MODEL:
        raise SystemExit(
            f"error: the index was built with {meta['embed_model']!r} but "
            f"EMBED_MODEL is {config.EMBED_MODEL!r}. Run `askdash index` again."
        )
    return InMemoryVectorStore.load(str(index_dir / STORE_FILE), embedding=get_embeddings())


def all_chunks(store: InMemoryVectorStore) -> list[Document]:
    """Every chunk in the store, in the order they were added.

    Keyword search needs the texts too, so they are read from here instead of
    being saved twice.
    """
    return [
        Document(id=doc_id, page_content=item["text"], metadata=item["metadata"])
        for doc_id, item in store.store.items()
    ]
