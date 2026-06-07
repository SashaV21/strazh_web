"""Build Chroma vector index from PDF documents in data/documents/."""

from rag.analyze.utils.embeddings import get_embedding_model
from rag.core.config import get_settings

from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def main() -> None:
    settings = get_settings()
    documents_path = "data/documents"

    pdf_loader = DirectoryLoader(
        documents_path, glob="**/*.pdf", loader_cls=PyPDFLoader, show_progress=True
    )
    txt_loader = DirectoryLoader(
        documents_path, glob="**/*.txt", loader_cls=TextLoader, show_progress=True
    )
    documents = pdf_loader.load() + txt_loader.load()
    if not documents:
        raise SystemExit(f"No documents found in {documents_path}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=100, length_function=len
    )
    chunks = splitter.split_documents(documents)

    Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        persist_directory=settings.chroma_db_path,
    )
    print(f"Chroma DB saved to {settings.chroma_db_path}")


if __name__ == "__main__":
    main()
