"""Step 2: Chunk. Split each document into small overlapping pieces.

A window CHUNK_SIZE characters wide slides along the text, moving forward by
CHUNK_SIZE - CHUNK_OVERLAP each time, so neighbouring chunks share their edges
and a sentence cut at one boundary is still whole in the next chunk.
"""

from askdash import config


def chunk_text(
    text: str,
    size: int = config.CHUNK_SIZE,
    overlap: int = config.CHUNK_OVERLAP,
) -> list[str]:
    """Split one string into overlapping pieces of at most `size` characters."""
    if overlap >= size:
        raise ValueError(f"overlap ({overlap}) must be smaller than size ({size})")

    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        if end < len(text):
            # Pull the end back to the last space so no word is cut in half.
            # Only if that space is past start + overlap: otherwise the next
            # chunk wouldn't move forward (one giant "word", e.g. a URL).
            space = _last_space(text, start, end)
            if space > start + overlap:
                end = space

        piece = text[start:end].strip()
        if piece:  # skip blank windows, they're a wasted embedding call
            chunks.append(piece)
        if end >= len(text):  # this window reached the end: stop, so we
            break             # don't add a tail that only repeats it

        # Step back `overlap` characters, then forward to the start of a word.
        start = end - overlap
        if not text[start - 1].isspace():
            space = _first_space(text, start, end)
            if space != -1:
                start = space + 1
    return chunks


def _last_space(text: str, start: int, end: int) -> int:
    """Index of the last whitespace character in text[start:end], or -1."""
    for i in range(end - 1, start - 1, -1):
        if text[i].isspace():
            return i
    return -1


def _first_space(text: str, start: int, end: int) -> int:
    """Index of the first whitespace character in text[start:end], or -1."""
    for i in range(start, end):
        if text[i].isspace():
            return i
    return -1


def chunk_documents(docs: list[dict]) -> list[dict]:
    """Chunk every document, copying its source info onto each chunk."""
    chunks = []
    for doc in docs:
        for piece in chunk_text(doc["text"]):
            chunks.append({
                "text": piece,
                "source": doc["source"],
                "page": doc.get("page"),
            })
    return chunks
