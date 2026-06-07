from langchain_huggingface import HuggingFaceEmbeddings

from rag.core.config import get_settings


def get_embedding_model() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=get_settings().embedding_model)
