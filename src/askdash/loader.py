"""Step 1: Load. Read every .md / .txt / .pdf file in a folder into LangChain Documents.

Each Document has the text in `page_content` and where it came from in
`metadata`: {"source": "handbook.md", "page": None}. Text files become one
Document each; PDFs become one Document per page, numbered from 1, so answers
can cite "security-training.pdf, page 2".

Reading a file needs no framework, so this builds the Documents itself
instead of using LangChain's loaders (they live in langchain-community, which
is being retired).
"""

import sys
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

from askdash import config


def load_documents(folder: Path) -> list[Document]:
    """Read every supported file under `folder`, subfolders included."""
    folder = Path(folder)
    docs = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in config.SUPPORTED_EXTENSIONS:
            continue
        if any(part.startswith(".") for part in path.relative_to(folder).parts):
            continue  # skip hidden files and folders like .git

        # Cite files by their path inside the docs folder, e.g. "hr/handbook.md".
        source = path.relative_to(folder).as_posix()
        try:
            if path.suffix.lower() == ".pdf":
                docs.extend(_load_pdf(path, source))
            else:
                docs.extend(_load_text(path, source))
        except Exception as e:  # one broken file shouldn't stop the whole index
            print(f"warning: skipped {source}: {e}", file=sys.stderr)
    return docs


def _load_text(path: Path, source: str) -> list[Document]:
    # errors="replace" turns bytes that aren't valid UTF-8 into "?" instead of crashing.
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return []
    return [Document(page_content=text, metadata={"source": source, "page": None})]


def _load_pdf(path: Path, source: str) -> list[Document]:
    docs = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        text = page.extract_text() or ""
        if text.strip():  # scanned pages have no text layer: skip them
            docs.append(Document(page_content=text, metadata={"source": source, "page": number}))
    return docs
