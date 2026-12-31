# n8n + JSM + RAG Integration project — RAG Service

## 1. Overview

The RAG service is a local advisory knowledge-retrieval component
within the n8n, Jira Service Management (JSM), and RAG Integration project.

It retrieves relevant records from a synthetic IT support knowledge
base and returns references to the n8n incident-intake workflow.

The service uses:

- FastAPI for the HTTP API.
- LangChain for document and vector-store integration.
- LangGraph for the retrieval workflow.
- Chroma for persistent vector storage.
- Hugging Face sentence-transformers for local embeddings.

The embedding model is `sentence-transformers/all-MiniLM-L6-v2`
and is configured to run on CPU.

## 2. Architecture

The RAG graph consists of three sequential nodes:

1. Retrieve — searches the Chroma vector store.
2. Analyse — filters retrieved candidates using a relevance threshold.
3. Return — prepares the advisory response and accepted references.

The current relevance threshold is `0.60` using Chroma cosine
distance. Lower distance indicates greater similarity.

This threshold is provisional and was calibrated against the
Project 4 synthetic knowledge base. It is not a universal confidence
score or a probability of correctness.

If no candidate satisfies the threshold, the service returns
`NO_MATCHES`.

## 3. Knowledge Base

The source dataset is:

`data/tickets.json`

It contains synthetic IT support records. The dataset is converted
into LangChain documents and indexed in Chroma.

The persistent vector store is generated locally at:

`storage/chroma/`

This directory is runtime data and is intentionally excluded from
version control. It must be regenerated from the source dataset
when setting up a fresh environment.

## 4. Requirements

The project was tested using Python 3.14.4.

The principal dependencies are:

- FastAPI
- Uvicorn
- LangChain Core
- LangChain Chroma
- LangChain Hugging Face
- LangGraph
- Sentence Transformers
- ChromaDB

The tested environment snapshot is available in
`requirements-recovery.txt`.

The standard `requirements.txt` contains the direct application
dependencies. The environment snapshot records the installed
dependency versions from the tested environment.

## 5. Environment Setup

From the repository root:

```bash
cd rag-service

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

For restoration using the captured environment snapshot:

```bash
pip install -r requirements-recovery.txt
```

The first embedding-model initialisation may download the model.
An internet connection is therefore required during the initial
model download unless the model is already cached locally.

## **6. Build the Vector Store**

Run this from the `rag-service` directory with the virtual
environment activated:

```bash
python -m app.indexing
```

The indexing process:

1. Loads and validates the synthetic ticket dataset.
2. Converts records into searchable documents.
3. Initialises the local embedding model.
4. Creates the Chroma collection.
5. Persists the vector store under `storage/chroma/`.

The indexing script refuses to overwrite an existing vector store.
Do not delete or rebuild the store casually.

## **7. Start the API**

After indexing:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API listens on port `8000`.

For local health verification:

```bash
curl http://127.0.0.1:8000/health
```

Expected healthy response:

```json
{
  "status": "ok",
  "service": "project4-rag-service",
  "graph_ready": true
}
```

## **8. Query the Knowledge Base**

Endpoint:

`POST /rag/query`

Example:

```bash
curl -X POST http://127.0.0.1:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "The Linux application server is running out of disk space",
    "top_k": 3
  }'
```

Request fields:

| Field | Description                                              |
| ----- | -------------------------------------------------------- |
| query | Search query; 1–2000 characters                          |
| top_k | Maximum candidates to retrieve; defaults to 3; range 1–7 |

The response includes the retrieval status, analysis summary,
matched ticket identifiers, references, similarity distances,
and an advisory note.

Possible retrieval outcomes include:

- `MATCHES_FOUND`
- `NO_MATCHES`

The API also returns HTTP 400 for invalid query input and HTTP 503
when the graph is not ready.

## **9. Evaluation and Calibration**

The repository includes:

- `rag_calibration.py`
- `rag_calibration_edge.py`
- `rag_query_verification_standalone.sh`
- `rag_calibration_baseline.json`
- `rag_calibration_edge.json`

The calibration scripts send test queries to the running API and
record the responses.

The baseline and edge evaluation artefacts capture observed
retrieval behaviour against the synthetic knowledge base. They
are demonstration evidence, not a statistically representative
benchmark or a production accuracy guarantee.

Run the calibration scripts from the `rag-service` directory while the API is running:

```bash
python rag_calibration.py
python rag_calibration_edge.py
```

The scripts write their result JSON files in the current working directory.

## **10. Integration Boundary and Limitations**

The RAG service is advisory only.

It does not independently:

- Validate incident submissions.
- Determine incident priority or assignment.
- Create or update JSM tickets.
- Execute remediation actions.
- Control the n8n workflow.

The deterministic n8n workflow remains responsible for validation,
classification, routing, ticket creation, idempotency, and notification
handling. Jira Service Management (JSM) manages the configured approval
lifecycle for applicable requests.

The service is a local RAG component exposed through an HTTP
interface. The Agent Integration Facade is a prototype interface.
This implementation is not a live autonomous agent integration,
MCP client/server, or production agent orchestration platform.

The knowledge base is synthetic and limited in scope. Retrieval
quality depends on the dataset, embedding model, and provisional
relevance threshold.

## **11. Operational Considerations**

- The service requires the Chroma index to exist before startup.
- The first embedding-model initialisation may require a download.
- CPU inference and local vector storage consume system resources.
- The service should be stopped when not required on resource-constrained systems.
- Future evaluation should use a broader, representative dataset before making production reliability or accuracy claims.
