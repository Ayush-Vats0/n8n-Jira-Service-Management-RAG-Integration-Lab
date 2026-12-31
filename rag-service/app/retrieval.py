from pathlib import Path

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from app.documents import build_ticket_documents


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "project4_support_knowledge"


def create_embeddings() -> HuggingFaceEmbeddings:
    """Initialise the local CPU embedding model."""

    return HuggingFaceEmbeddings(
        model_name=MODEL_NAME,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def build_vector_store(
    dataset_path: str | Path,
    persist_directory: str | Path,
) -> Chroma:
    """Build and persist the Chroma vector store from ticket documents."""

    documents = build_ticket_documents(dataset_path)
    embeddings = create_embeddings()

    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(persist_directory),
        collection_metadata={"hnsw:space": "cosine"},
        ids=[document.metadata["ticket_id"] for document in documents],
    )

    return vector_store


def load_vector_store(
    persist_directory: str | Path,
) -> Chroma:
    """Load an existing persistent Chroma vector store."""

    embeddings = create_embeddings()

    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(persist_directory),
        embedding_function=embeddings,
    )


def search_tickets(
    vector_store: Chroma,
    query: str,
    limit: int = 3,
) -> list[dict]:
    """Retrieve the most similar support tickets."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit < 1:
        raise ValueError("Search limit must be at least 1.")

    results = vector_store.similarity_search_with_score(
        query,
        k=limit,
    )

    return [
        {
            "ticket_id": document.metadata["ticket_id"],
            "title": document.metadata["title"],
            "category": document.metadata["category"],
            "content": document.page_content,
            "distance": float(distance),
        }
        for document, distance in results
    ]
