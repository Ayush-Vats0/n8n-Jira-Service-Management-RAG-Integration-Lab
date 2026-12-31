# n8n+JSM+RAG Integration — Deployment Notes

## 1. Purpose

This document describes the local development deployment of the n8n+JSM+RAG Integration project.

It covers:

- Development environment and prerequisites.
- Docker Compose deployment.
- n8n and Mailpit services.
- Local RAG service deployment.
- Connectivity between Docker containers and the WSL host.
- External Jira Service Management connectivity.
- Health checks and operational verification.
- Startup, shutdown and recovery considerations.
- Deployment limitations.

The deployment documented here represents the tested development environment. It is not a production deployment specification.

## 2. Deployment Topology

The project uses a hybrid local deployment.

| Component | Deployment location | Runtime |
|---|---|---|
| n8n | Ubuntu WSL Docker environment | Docker container |
| Mailpit | Ubuntu WSL Docker environment | Docker container |
| RAG service | Ubuntu WSL | Python virtual environment and Uvicorn |
| Chroma | Ubuntu WSL | Local persistent vector storage |
| Jira Service Management | External cloud service | Atlassian JSM |

n8n and Mailpit run as Docker Compose services. The RAG service runs directly in the WSL environment.

Jira Service Management is accessed externally through its REST API.

## 3. Development Environment

### 3.1 Operating Environment

The tested environment is:

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 26.04.1 LTS under WSL |
| Python | 3.14.4 |
| Docker | Docker Engine under Ubuntu WSL |
| n8n | 3.7.5 |
| RAG application server | Uvicorn 0.58.0 |
| Vector database | Chroma |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |

The development machine has limited resources:

- Approximately 3.8 GiB of memory available to the WSL environment.
- Four virtual CPUs.
- Local persistent storage.

Resource availability influenced the decision to run the RAG service separately and to apply resource limits to the n8n container.

### 3.2 Repository Layout

The principal deployment-related locations are:

```text
n8n_JSM_rag_integration/
├── demos/
│   └── n8n/
│       └── compose.yaml
├── rag-service/
│   ├── app/
│   ├── data/
│   ├── storage/
│   ├── .venv/
│   ├── requirements.txt
│   └── requirements-recovery.txt
├── docs/
└── test-results/
```

The Python virtual environment and generated Chroma storage are runtime assets. They are not intended to be committed as application source files.

## 4. Docker Compose Deployment

### 4.1 Compose Configuration

The Docker Compose configuration is maintained at:

`demos/n8n/compose.yaml`

It defines two services:

1. n8n.
2. Mailpit.

Both services use persistent or container-managed runtime state as configured in the Compose file.

### 4.2 n8n Configuration

The n8n service uses:

| Setting | Configuration |
|---|---|
| Container name | `project4-n8n` |
| Image | `docker.n8n.io/n8nio/n8n:latest` |
| Container port | 5678 |
| Host binding | `127.0.0.1:5678` |
| Time zone | `Asia/Kolkata` |
| Restart policy | `unless-stopped` |
| Persistent volume | `n8n_data` |
| Memory limit | 1536 MB |
| CPU limit | 1.5 CPUs |
| Process limit | 256 |

The named Docker volume preserves n8n application data across container recreation.

The configured image uses the `latest` tag. This reflects the current Compose configuration and does not provide an immutable image-version pin.

### 4.3 Mailpit Configuration

Mailpit is deployed as the SMTP testing service.

| Setting | Configuration |
|---|---|
| Container name | `project4-mailpit` |
| Image | `axllent/mailpit:latest` |
| Web interface port | 8025 |
| Host binding | `127.0.0.1:8025` |
| Restart policy | `unless-stopped` |

The web interface is available locally at:

`http://localhost:8025`

The SMTP service uses Mailpit's container-network endpoint. From another service on the same Compose network, the standard Mailpit SMTP endpoint is:

`mailpit:1025`

The Compose configuration exposes the web interface to the host; it does not publish the SMTP port to the host interface.

Mailpit captures test messages for inspection. It is not a production email-delivery provider.

### 4.4 Starting the Docker Services

Run the following from the repository root:

```bash
docker compose -f demos/n8n/compose.yaml up -d
```

Check service status:

```bash
docker compose -f demos/n8n/compose.yaml ps
```

Inspect n8n logs:

```bash
docker logs project4-n8n
```

Inspect Mailpit logs:

```bash
docker logs project4-mailpit
```

The n8n interface should be available at:

`http://localhost:5678`

The Mailpit interface should be available at:

`http://localhost:8025`

## 5. RAG Service Deployment

### 5.1 Application Location

The RAG service is maintained in:

`rag-service/`

It runs independently of the Docker Compose services.

Its implementation uses:

- FastAPI.
- Uvicorn.
- LangChain.
- LangGraph.
- Chroma.
- Sentence Transformers.

### 5.2 Python Environment

The service uses a local Python virtual environment:

`rag-service/.venv/`

The standard application dependencies are specified in:

`rag-service/requirements.txt`

A tested environment dependency snapshot is also maintained in:

`rag-service/requirements-recovery.txt`

The standard requirements file defines the direct application dependencies. The recovery snapshot records a more extensive set of installed dependency versions
from the tested environment.

### 5.3 Environment Setup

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

The first embedding-model initialisation may download the model. An internet connection is therefore required during initialisation unless the model is
already cached locally.

### 5.4 Vector Store Initialisation

The indexing implementation reads the synthetic knowledge-base records from the application's data directory and creates the Chroma vector store.

Run the indexing operation from the `rag-service` directory:

```bash
python -m app.indexing
```

The indexing implementation refuses to overwrite an existing vector store.

This safeguard prevents accidental replacement of an existing indexed knowledge base.

Do not remove the existing Chroma storage or rerun indexing unless a deliberate rebuild is intended.

The persistent Chroma data is stored under:

`rag-service/storage/chroma/`

This directory contains generated runtime data and is excluded from Git.

### 5.5 Starting the RAG API

With the virtual environment activated and the vector store initialised:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The service listens on port 8000.

The `0.0.0.0` bind allows the service to accept connections through the WSL network interfaces. It does not, by itself, establish that the service is
safely exposed to an external network.

### 5.6 Health Check

Run:

```bash
curl http://localhost:8000/health
```

The expected healthy response is:

```json
{
  "status": "ok",
  "service": "project4-rag-service",
  "graph_ready": true
}
```

The health endpoint verifies that the application is running and that the RAG graph is ready.

### 5.7 Query Endpoint

The service exposes:

`POST /rag/query`

The endpoint accepts a query and optional retrieval parameters.

Example request:

```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query":"How do I investigate Linux disk space issues?","top_k":3}'
```

The response provides the retrieval result and relevant advisory information.

The endpoint is intended for internal workflow integration and testing.

## 6. Docker-to-WSL Connectivity

The n8n container and RAG application run in different network contexts.

The RAG service listens on the WSL host, while n8n executes inside Docker.

Consequently, the RAG integration must use an address reachable from the n8n container rather than assuming that the container's `localhost` refers to the WSL host.

The project includes a Docker-to-WSL connectivity verification under the PRE test evidence.

The actual RAG endpoint configured in the n8n workflow must remain consistent with the tested connectivity arrangement.

A successful host-side request to `localhost:8000` does not, by itself, prove that the Docker container can reach the service.

Connectivity must be verified from the container's network context.

## 7. Jira Service Management Connectivity

Jira Service Management is an external cloud service.

It is not deployed in the local Docker environment.

n8n communicates with JSM through the configured REST API integration.

The integration requires:

- A valid JSM service project.
- The configured request types.
- The required request-form fields and custom-field mappings.
- Appropriate API credentials and permissions.
- A valid external JSM endpoint.

The incident and access-request integrations use separate request types and payload structures.

Credentials must be maintained through the configured n8n credential mechanism. They must not be committed to the repository or embedded in documentation,
scripts or example payloads.

The exact API field mapping and integration behaviour are documented separately in `docs/n8n/jsm-integration-design.md`.

## 8. Startup Sequence

The development environment can be started in the following order:

1. Start the Docker Compose services.
2. Verify that n8n is available.
3. Verify that Mailpit is available.
4. Activate the RAG Python virtual environment.
5. Start the RAG API.
6. Verify the RAG health endpoint.
7. Verify Docker-to-WSL connectivity.
8. Verify the configured external JSM connection.
9. Execute the intended workflow tests.

The RAG service must be running for tests that require successful retrieval.

For tests specifically intended to verify RAG unavailability, stop the service deliberately and preserve the corresponding test evidence.

Access-request tests do not require RAG retrieval.

## 9. Shutdown and Resource Management

### 9.1 Stopping the RAG Service

Stop the interactive Uvicorn process using:

`Ctrl+C`

This stops the API process without deleting the virtual environment or Chroma data.

### 9.2 Stopping Docker Services

From the repository root:

```bash
docker compose -f demos/n8n/compose.yaml stop
```

To remove the containers and Compose network while retaining named-volume data:

```bash
docker compose -f demos/n8n/compose.yaml down
```

Do not use `docker compose down -v` unless deletion of the persistent n8n volume is explicitly intended.

Removing the volume can delete the stored n8n application data.

### 9.3 Resource Considerations

The local development environment has limited memory.

The RAG embedding model and vector retrieval operations consume additional resources.

The n8n container therefore has explicit memory, CPU and process limits.

The RAG service should be stopped when it is not required, especially when the machine is under memory pressure.

## 10. Runtime Logs and Evidence

### 10.1 n8n Logs

The n8n container logs can be inspected using:

```bash
docker logs project4-n8n
```

For a live view:

```bash
docker logs -f project4-n8n
```

### 10.2 Mailpit Evidence

Mailpit provides a web interface for inspecting captured SMTP messages.

The interface is available at:

`http://localhost:8025`

Relevant messages should be captured as test evidence when notification behaviour is part of the scenario.

### 10.3 RAG Logs

Uvicorn writes application output to its standard output and standard error streams.

An interactive terminal session does not automatically create a persistent log file.

For future runs where persistent log capture is required, start Uvicorn with output redirected through `tee`:

```bash
mkdir -p ../test-results/rag

uvicorn app.main:app --host 0.0.0.0 --port 8000 \
  2>&1 | tee -a ../test-results/rag/uvicorn_$(date +%Y%m%d).log
```

This captures logs generated during that run. It does not reconstruct earlier terminal output.

### 10.4 Test Evidence

The project maintains separate locations for:

- Pre-test readiness evidence.
- Phase-based functional test evidence.
- RAG service verification.
- Historical n8n-only evidence.
- Screenshots and external-system observations.

The test strategy and test-results register identify the relevant evidence locations.

## 11. Deployment and Recovery Limitations

The current deployment has the following limitations:

1. The deployment is intended for local development and demonstration.
2. The Docker images currently use `latest` tags rather than immutable image digests.
3. The RAG service runs directly in WSL rather than as a separately managed production service.
4. No production-grade process supervisor has been established for the RAG service.
5. The local Chroma vector store is not a highly available database deployment.
6. The environment does not demonstrate production-scale monitoring or alerting.
7. The deployment does not establish a complete production secret-management architecture.
8. SMTP delivery is verified using Mailpit rather than a production email provider.
9. JSM is an external dependency and its availability and API permissions affect integration execution.
10. The current resource limits and deployment arrangement are specific to the development machine.

## 12. Production Deployment Considerations

A production deployment would require additional engineering work, including:

- Immutable and controlled container image versions.
- Dedicated deployment infrastructure.
- Managed secrets and credential rotation.
- Authentication and authorization for internal APIs.
- TLS configuration and network security controls.
- Durable logging and centralized monitoring.
- Backup and restoration procedures.
- Persistent and managed vector storage.
- Service supervision and health-based restart policies.
- Defined recovery procedures for external integration failures.
- Production email-delivery configuration.
- Load, performance and resilience testing.

These capabilities are not claimed as implemented by the current project.

## 13. Deployment Summary

The n8n+JSM+RAG Integration development environment combines Docker-based workflow and SMTP services with a locally hosted RAG application and an external
Jira Service Management instance.

The arrangement demonstrates cross-platform connectivity and integration while remaining suitable for a resource-constrained local development environment.

The deployment documentation distinguishes the verified development configuration from the additional controls and infrastructure required for production operation.
