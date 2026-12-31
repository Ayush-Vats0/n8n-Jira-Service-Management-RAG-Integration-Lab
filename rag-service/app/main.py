from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.graph import build_rag_graph
from app.retrieval import load_vector_store


BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_STORE_PATH = BASE_DIR / "storage" / "chroma"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise retrieval infrastructure when the API starts."""

    if not VECTOR_STORE_PATH.exists():
        raise RuntimeError(
            "Chroma storage does not exist. Build the vector store first."
        )

    vector_store = load_vector_store(VECTOR_STORE_PATH)
    app.state.rag_graph = build_rag_graph(vector_store)

    yield

    app.state.rag_graph = None


app = FastAPI(
    title="Project 4 - Agent Integration Facade",
    description=(
        "A local RAG service providing advisory references "
        "from a synthetic IT support knowledge base."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


class RAGQuery(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=7)


@app.get("/health")
def health(request: Request):
    """Report whether the RAG graph is initialised."""

    graph_ready = getattr(request.app.state, "rag_graph", None) is not None

    return {
        "status": "ok" if graph_ready else "not_ready",
        "service": "project4-rag-service",
        "graph_ready": graph_ready,
    }


@app.post("/rag/query")
def query_knowledge_base(
    payload: RAGQuery,
    request: Request,
) -> dict[str, Any]:
    """Execute the Retrieve → Analyse → Return graph."""

    if not payload.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot contain only whitespace.",
        )

    graph = getattr(request.app.state, "rag_graph", None)

    if graph is None:
        raise HTTPException(
            status_code=503,
            detail="RAG service is not ready.",
        )

    try:
        result = graph.invoke(
            {
                "query": payload.query.strip(),
                "top_k": payload.top_k,
            }
        )

        return result["response"]

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error
