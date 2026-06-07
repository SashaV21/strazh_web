from langchain_chroma import Chroma

from rag.analyze.utils.embeddings import get_embedding_model
from rag.core.config import get_settings


def load_chroma_db() -> Chroma:
    settings = get_settings()
    return Chroma(
        persist_directory=settings.chroma_db_path,
        embedding_function=get_embedding_model(),
    )


def get_retriever():
    db = load_chroma_db()
    return db.as_retriever(search_kwargs={"k": get_settings().top_k})
