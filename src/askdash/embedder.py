"""Step 3: Embed. Turn text into vectors with a local Ollama embedding model.

nomic-embed-text was trained with different prefixes for documents and
questions, and search is worse without them. LangChain's OllamaEmbeddings
doesn't add them, so this subclass does.
"""

from langchain_ollama import OllamaEmbeddings

from askdash import config


class PrefixedOllamaEmbeddings(OllamaEmbeddings):
    """OllamaEmbeddings that adds the document / query prefixes from config."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return super().embed_documents([config.EMBED_DOC_PREFIX + t for t in texts])

    def embed_query(self, text: str) -> list[float]:
        # The parent's embed_query calls self.embed_documents, which would add
        # the document prefix too. Call the parent's embed_documents directly.
        return super().embed_documents([config.EMBED_QUERY_PREFIX + text])[0]

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        return await super().aembed_documents([config.EMBED_DOC_PREFIX + t for t in texts])

    async def aembed_query(self, text: str) -> list[float]:
        return (await super().aembed_documents([config.EMBED_QUERY_PREFIX + text]))[0]


def get_embeddings() -> PrefixedOllamaEmbeddings:
    return PrefixedOllamaEmbeddings(model=config.EMBED_MODEL, base_url=config.OLLAMA_HOST)
