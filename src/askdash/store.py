"""Step 4: Store and search. Keep the vectors on disk and find the closest chunks.

The index is two files in INDEX_DIR:
    vectors.npy   one row per chunk (numpy's own binary format)
    chunks.json   the chunk texts and sources, in the same order as the rows,
                  plus which embedding model made the vectors

Search is naive on purpose: score the question against every chunk and keep
the best. The embedder normalizes vectors to length 1, so the dot product
is the cosine similarity.
"""

import json
from pathlib import Path

import numpy as np

from askdash import config

VECTORS_FILE = "vectors.npy"
CHUNKS_FILE = "chunks.json"


def save_index(vectors: np.ndarray, chunks: list[dict], index_dir: Path) -> None:
    """Write the vectors and their chunks to index_dir, replacing any old index."""
    if len(vectors) != len(chunks):
        raise ValueError(f"{len(vectors)} vectors but {len(chunks)} chunks")
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)

    np.save(index_dir / VECTORS_FILE, vectors)
    meta = {"embed_model": config.EMBED_MODEL, "chunks": chunks}
    (index_dir / CHUNKS_FILE).write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_index(index_dir: Path) -> tuple[np.ndarray, list[dict]]:
    """Read back what save_index wrote. Raises FileNotFoundError if there's none."""
    index_dir = Path(index_dir)
    vectors = np.load(index_dir / VECTORS_FILE)
    meta = json.loads((index_dir / CHUNKS_FILE).read_text(encoding="utf-8"))

    # Vectors from different models live in different spaces: comparing a
    # question embedded by one model with chunks from another gives nonsense.
    if meta["embed_model"] != config.EMBED_MODEL:
        raise SystemExit(
            f"error: the index was built with {meta['embed_model']!r} but "
            f"EMBED_MODEL is {config.EMBED_MODEL!r}. Run `askdash index` again."
        )
    return vectors, meta["chunks"]


def search(
    query_vector: np.ndarray,
    vectors: np.ndarray,
    chunks: list[dict],
    top_k: int = config.TOP_K,
) -> list[tuple[dict, float]]:
    """Return the top_k (chunk, score) pairs, best first."""
    scores = vectors @ query_vector  # one cosine similarity per chunk
    best = np.argsort(scores)[::-1][:top_k]
    return [(chunks[i], float(scores[i])) for i in best]
