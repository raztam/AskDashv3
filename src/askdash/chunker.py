"""Step 2: Chunk. Split each Document into small overlapping pieces.

RecursiveCharacterTextSplitter tries the separators in order: paragraphs
("\\n\\n"), then lines, then spaces, then single characters. It splits on the
first one that gets pieces under CHUNK_SIZE characters, then merges small
pieces back together up to that size, with up to CHUNK_OVERLAP characters
shared between neighbours. So chunks tend to end at a paragraph or line
break, and never cut a word unless one word is longer than a chunk.

Each chunk keeps its Document's metadata (source and page).
"""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from askdash import config


def chunk_documents(docs: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )
    return splitter.split_documents(docs)
