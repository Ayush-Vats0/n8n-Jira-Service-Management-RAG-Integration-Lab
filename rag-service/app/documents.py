import json
from pathlib import Path

from langchain_core.documents import Document


REQUIRED_FIELDS = {
    "ticket_id",
    "title",
    "description",
    "environment",
    "component",
    "category",
    "tags",
    "root_cause",
    "investigation",
    "resolution",
    "verification",
}


def format_ticket_content(ticket: dict) -> str:
    """Convert a structured ticket into searchable text."""

    investigation = "\n".join(
        f"- {step}" for step in ticket["investigation"]
    )

    resolution = "\n".join(
        f"- {step}" for step in ticket["resolution"]
    )

    return f"""
Ticket ID: {ticket["ticket_id"]}
Title: {ticket["title"]}

Description:
{ticket["description"]}

Environment: {ticket["environment"]}
Component: {ticket["component"]}
Category: {ticket["category"]}
Tags: {", ".join(ticket["tags"])}

Root Cause:
{ticket["root_cause"]}

Investigation:
{investigation}

Resolution:
{resolution}

Verification:
{ticket["verification"]}
""".strip()


def build_ticket_documents(dataset_path: str | Path) -> list[Document]:
    """Load synthetic support tickets and convert them into LangChain documents."""

    dataset_path = Path(dataset_path)

    with dataset_path.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    records = dataset.get("records")

    if not isinstance(records, list):
        raise ValueError("Dataset must contain a records list.")

    documents = []

    for index, ticket in enumerate(records):
        if not isinstance(ticket, dict):
            raise ValueError(f"Record {index} is not a valid object.")

        missing_fields = REQUIRED_FIELDS - ticket.keys()

        if missing_fields:
            raise ValueError(
                f"Record {index} is missing fields: "
                f"{', '.join(sorted(missing_fields))}"
            )

        metadata = {
            "ticket_id": ticket["ticket_id"],
            "title": ticket["title"],
            "environment": ticket["environment"],
            "component": ticket["component"],
            "category": ticket["category"],
            "tags": ", ".join(ticket["tags"]),
            "source": "tickets.json",
            "record_type": "synthetic_support_ticket",
        }

        document = Document(
            page_content=format_ticket_content(ticket),
            metadata=metadata,
        )

        documents.append(document)

    return documents
