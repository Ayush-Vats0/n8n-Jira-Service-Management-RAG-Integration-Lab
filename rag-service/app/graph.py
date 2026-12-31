from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from app.retrieval import search_tickets


# Provisional relevance threshold calibrated against the
# Project 4 synthetic knowledge base.
# Lower cosine distance indicates greater similarity.
MAX_DISTANCE = 0.60


class RAGState(TypedDict, total=False):
    query: str
    top_k: int
    retrieved_tickets: list[dict[str, Any]]
    relevant_tickets: list[dict[str, Any]]
    analysis: dict[str, Any]
    response: dict[str, Any]


def retrieve_node(state: RAGState, vector_store) -> dict:
    """Retrieve candidate support records from Chroma."""

    query = state.get("query", "").strip()

    if not query:
        raise ValueError("A non-empty query is required.")

    top_k = state.get("top_k", 3)

    results = search_tickets(
        vector_store=vector_store,
        query=query,
        limit=top_k,
    )

    return {
        "retrieved_tickets": results
    }


def analyse_node(state: RAGState) -> dict:
    """Filter weak retrieval candidates and analyse relevant records."""

    tickets = state.get("retrieved_tickets", [])

    relevant_tickets = [
        ticket
        for ticket in tickets
        if (
            isinstance(ticket.get("distance"), (int, float))
            and ticket["distance"] <= MAX_DISTANCE
        )
    ]

    if not relevant_tickets:
        return {
            "relevant_tickets": [],
            "analysis": {
                "result": "NO_MATCHES",
                "summary": (
                    "No sufficiently relevant support records "
                    "were found for the supplied query."
                ),
                "matched_ticket_ids": [],
                "primary_reference": None,
            }
        }

    primary = relevant_tickets[0]

    return {
        "relevant_tickets": relevant_tickets,
        "analysis": {
            "result": "MATCHES_FOUND",
            "summary": (
                f"Retrieved {len(relevant_tickets)} relevant synthetic "
                f"support record(s). The closest reference is "
                f"{primary['ticket_id']}: {primary['title']} "
                f"(category: {primary['category']})."
            ),
            "matched_ticket_ids": [
                ticket["ticket_id"]
                for ticket in relevant_tickets
            ],
            "primary_reference": primary["ticket_id"],
        }
    }


def return_node(state: RAGState) -> dict:
    """Prepare the final response with accepted source references."""

    tickets = state.get("relevant_tickets", [])
    analysis = state.get("analysis", {})

    response = {
        "status": analysis.get("result", "UNKNOWN"),
        "query": state.get("query", ""),
        "retrieved_count": len(tickets),
        "analysis": analysis,
        "references": tickets,
        "advisory_note": (
            "These are synthetic historical support records for a "
            "portfolio demonstration. They are reference material, "
            "not a confirmed diagnosis or an instruction to execute "
            "a remediation."
        ),
    }

    return {
        "response": response
    }


def build_rag_graph(vector_store):
    """Build and compile the three-node RAG workflow."""

    graph = StateGraph(RAGState)

    graph.add_node(
        "retrieve",
        lambda state: retrieve_node(state, vector_store),
    )

    graph.add_node(
        "analyse",
        analyse_node,
    )

    graph.add_node(
        "return",
        return_node,
    )

    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "analyse")
    graph.add_edge("analyse", "return")
    graph.add_edge("return", END)

    return graph.compile()
