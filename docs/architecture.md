# n8n+JSM+RAG Integration

## 1. Overview

This project implements an IT Support Incident Intake, Classification and Routing workflow using multiple automation and integration platforms.

The system extends the original n8n-only incident automation workflow into an integrated solution involving:

- **n8n** — workflow orchestration, deterministic validation, classification, routing and execution control.
- **Jira Service Management (JSM)** — external ITSM request creation and lifecycle management.
- **FastAPI, LangGraph, LangChain and Chroma** — a local Retrieval-Augmented Generation (RAG) advisory service.
- **Mailpit** — SMTP notification delivery and verification during development and testing.

The architecture separates deterministic workflow decisions from knowledge retrieval.
RAG provides contextual information but does not control incident classification, priority, assignment, approval or ticket creation.

## 2. Architectural Objectives

The system is designed to demonstrate:

1. Structured incident and access-request intake.
2. Deterministic validation and classification.
3. Automated routing based on request type and classification.
4. Integration with an external ITSM platform.
5. Advisory knowledge retrieval through a separate RAG service.
6. Graceful handling of RAG service unavailability.
7. Idempotent request processing and duplicate prevention.
8. Handling of definite and ambiguous ITSM creation outcomes.
9. SMTP notification integration.
10. Human approval boundaries for access requests.
11. Evidence-based functional testing and operational verification.

## 3. High-Level Architecture

The architecture consists of four principal layers:

1. Intake and workflow orchestration.
2. Knowledge retrieval and advisory processing.
3. ITSM integration and request lifecycle management.
4. Notification and execution-state management.

### 3.1 Logical Component View

```text
                  Request Source
                        |
                        v
                +---------------+
                |  n8n Webhook  |
                +---------------+
                        |
                        v
             +----------------------+
             | Validation and      |
             | Request Processing  |
             +----------------------+
                        |
             +----------+----------+
             |                     |
             v                     v
      Incident Request       Access Request
             |                     |
             v                     |
      Classification               |
             |                     |
             v                     |
       RAG Advisory                |
       (FastAPI)                   |
             |                     |
             v                     |
      Advisory Context             |
             |                     |
             +----------+----------+
                        |
                        v
              +-------------------+
              | JSM Integration   |
              | and Reconciliation|
              +-------------------+
                        |
                        v
              +-------------------+
              | JSM Request       |
              | Creation          |
              +-------------------+
                        |
                        v
              +-------------------+
              | Execution State   |
              | and Idempotency   |
              +-------------------+
                        |
                        v
              +-------------------+
              | SMTP Notification|
              +-------------------+
                        |
                        v
                  Request Result
```

The diagram represents the logical processing sequence. The actual n8n workflow contains separate success, failure and reconciliation branches,
and the access-request path bypasses RAG.

## 4. Component Responsibilities

### 4.1 n8n — Workflow Orchestration

n8n is the central orchestration platform.

Its responsibilities include:

- Receiving incoming requests through a webhook.
- Validating the request payload and mandatory fields.
- Determining whether a request requires automated processing or manual review.
- Classifying incidents and assigning priority.
- Routing requests to the appropriate processing branch.
- Invoking the RAG service for incident requests.
- Preparing and submitting JSM requests.
- Maintaining idempotency and execution records.
- Handling integration failures and ambiguous outcomes.
- Triggering SMTP notifications.
- Returning the appropriate HTTP response.

The workflow owns deterministic business rules and execution control.

RAG output is not permitted to override these decisions.

### 4.2 Jira Service Management — ITSM Platform

Jira Service Management provides the external ITSM request-management layer.

The integration supports two request categories:

| Request category | JSM request type | Processing path |
|---|---:|---|
| Incident | 8 | Classification, RAG advisory retrieval and JSM request creation |
| Access request | 2 | Access-field validation and JSM request creation, bypassing RAG |

JSM receives the structured request information prepared by n8n.

The integration also supports correlation and reconciliation so that an ambiguous request-creation outcome can be investigated before another creation attempt is made.

Access requests can enter a pending-approval state through the configured JSM approval mechanism.

The existence of a pending-approval state does not, by itself, demonstrate that independent approval and rejection have been fully validated.

### 4.3 RAG Advisory Service

The RAG service is implemented as a local Python application using:

- FastAPI for the HTTP interface.
- LangGraph for the retrieval and analysis workflow.
- LangChain for document and retrieval integration.
- Chroma for vector storage.
- Sentence Transformers for local embedding generation.

The service exposes a health endpoint and a RAG query endpoint.

Its logical processing sequence is:

1. Retrieve relevant knowledge-base records.
2. Analyse candidate relevance.
3. Return matching references or a no-match result.

The knowledge base contains synthetic IT support records.

The service is advisory. It does not create or update JSM requests, determine final priority, assign teams, authorize access or execute workflow actions.

### 4.4 Mailpit — SMTP Verification

Mailpit provides an SMTP test environment for notification verification.

n8n sends notification messages through the configured SMTP integration. Mailpit captures those messages so that their delivery and contents can be
inspected during testing.

Mailpit is used as a development and testing service. Its use does not establish that a production email-delivery provider has been configured.

## 5. Request Processing Paths

### 5.1 Incident Request Path

The incident path follows this general sequence:

1. Receive the incident submission.
2. Validate the request structure and mandatory fields.
3. Determine whether the request can be processed automatically.
4. Apply deterministic classification, priority and routing rules.
5. Invoke the RAG service for advisory knowledge retrieval.
6. Continue processing with available advisory information, or use the fallback path if RAG is unavailable.
7. Prepare the JSM incident request.
8. Submit the request to JSM.
9. Record the resulting execution state.
10. Send the configured SMTP notification.
11. Return the workflow response.

RAG availability is not a prerequisite for incident processing. A RAG service failure must not automatically prevent an otherwise valid incident
from proceeding through the workflow.

### 5.2 Access Request Path

The access-request path is separate from the incident knowledge-retrieval path.

Its general sequence is:

1. Receive the access request.
2. Validate the mandatory access-request fields.
3. Apply deterministic request classification and routing.
4. Bypass RAG retrieval.
5. Prepare the JSM access request using the configured request type and field mappings.
6. Submit the request to JSM.
7. Record the resulting execution state.
8. Send the configured SMTP notification.
9. Return the workflow response.

The access-request form requires:

- System or resource.
- Access level.
- Request duration.
- Business justification.

JSM approval configuration is used to place eligible access requests into a pending-approval state.

### 5.3 Manual Review Path

Requests that cannot safely proceed through automated processing are routed to manual review.

In the current implementation, the manual-review path is terminal.

It returns HTTP 202 and does not create a JSM request, send an SMTP notification or create an idempotency record.

This is an intentional boundary in the current implementation, not a claim that a separate human-review queue or case-management system has been implemented.

## 6. Idempotency and Execution-State Management

The workflow maintains execution records to prevent duplicate processing and to support recovery from integration failures.

The idempotency mechanism distinguishes between completed, failed and in-progress execution states.

The intended behaviour includes:

- Detecting a previously completed request.
- Preventing unnecessary duplicate JSM creation.
- Recording definite JSM creation failures.
- Handling ambiguous creation outcomes through reconciliation.
- Updating the execution record after the outcome is established.

A request-creation timeout or lost client response does not necessarily mean that JSM failed to create the request.

Therefore, the workflow must not blindly repeat a JSM creation request after an ambiguous outcome.

Instead, it uses the configured correlation identifier to investigate whether the request already exists.

## 7. Failure Handling and Recovery Boundaries

The architecture distinguishes between failures in different components.

### 7.1 RAG Service Failure

If the RAG service is unavailable or returns an unusable result, the workflow follows its fallback path.

Incident processing can continue without advisory references.

### 7.2 Definite JSM Failure

When the JSM integration returns a definite failure, the workflow normalizes the error and records the failed execution state.

A failed request must not be represented as successfully created.

### 7.3 Ambiguous JSM Outcome

When the outcome of a JSM creation request cannot be established from the client response, the workflow uses reconciliation.

The correlation identifier is used to search for the corresponding request before another creation attempt is considered.

### 7.4 SMTP Failure

SMTP notification handling is configured to allow workflow continuation when the notification operation encounters an error.

This behaviour provides execution continuity; it does not implement a durable notification queue, guaranteed delivery or automatic retry mechanism.

## 8. Data and Integration Boundaries

The architecture uses distinct responsibilities for each platform.

| Component | Data or responsibility |
|---|---|
| n8n | Incoming payloads, deterministic processing, routing and execution control |
| n8n Data Table | Idempotency and execution-state records |
| RAG service | Synthetic knowledge-base retrieval and advisory references |
| Chroma | Persistent vector representation of the RAG knowledge base |
| JSM | External ITSM requests and approval lifecycle |
| Mailpit | Captured SMTP messages for testing |

The RAG knowledge base and JSM request records serve different purposes.

RAG retrieves reference material. JSM stores and manages the actual ITSM requests.

## 9. Deployment Topology

The development environment uses the following deployment arrangement:

- n8n runs in Docker.
- Mailpit runs in Docker.
- The RAG service runs locally in the Ubuntu WSL environment through its Python virtual environment and Uvicorn.
- Jira Service Management is accessed as an external cloud service.

The n8n and Mailpit container ports are bound to the local loopback interface in the Compose configuration.

The RAG service exposes its HTTP interface to the local development environment for integration with n8n.

This topology is a development and demonstration arrangement. It is not a production high-availability deployment.

## 10. Security and Operational Considerations

The current implementation is a controlled demonstration environment.

The following limitations must be considered:

- The local RAG API is not a production-hardened service.
- The architecture does not establish a complete production authentication and authorization model.
- External JSM access depends on configured credentials and permissions.
- SMTP verification through Mailpit does not establish production email delivery.
- The local vector store is runtime data and is not treated as source-controlled application code.
- The workflow's error-continuation behaviour must not be confused with durable recovery.
- Production deployment would require appropriate secret management, access controls, monitoring, backup and recovery procedures.

## 11. Agent Integration Boundary

The project includes an Agent Integration Facade as a prototype interface for the RAG advisory capability.

The facade demonstrates a possible integration boundary between the workflow and a knowledge-oriented service.

It is not a live agent runtime.

The current implementation does not establish:

- A deployed autonomous agent.
- A production agent orchestration framework.
- An MCP client or MCP server integration.
- Agent-controlled JSM operations.
- Production-grade agent authentication or authorization.
- Autonomous decision-making or execution.

The workflow remains deterministic and controls all consequential ITSM operations.

## 12. Known Limitations

The following limitations are part of the current project scope:

1. The RAG knowledge base contains synthetic support records rather than an enterprise production knowledge base.
2. The relevance threshold is provisional and calibrated against the available synthetic dataset. It is not a universal confidence score.
3. RAG retrieval is advisory and does not determine workflow decisions.
4. The native JSM approval configuration and pending state were verified, but independent multi-user approval and
   rejection were not fully tested because a second approver account was unavailable.
5. Power Automate was not integrated because an appropriate subscription was unavailable.
6. SMTP verification was performed through Mailpit rather than a production email provider.
7. The deployment is a local development environment and does not demonstrate production-scale availability or resilience.

## 13. Testing and Evidence

The integrated implementation is evaluated through phase-based functional testing.

The test evidence includes:

- HTTP request and response records.
- n8n execution records.
- Idempotency Data Table observations.
- JSM request records.
- Mailpit notification evidence.
- RAG health and retrieval evidence.
- Failure and reconciliation observations.
- Screenshots of relevant workflow branches and execution results.

Historical n8n-only test evidence is retained separately from the integrated implementation's evidence.

Functional testing and production smoke testing are treated as separate activities.

The current test register records the status and limitations of individual scenarios.
A scenario that has only been partially verified must not be represented as fully passed.

## 14. Architectural Summary

Project 4 demonstrates the progression from a standalone n8n automation workflow to a multi-platform ITSM automation system.

The architecture combines deterministic workflow orchestration, external ITSM integration, advisory knowledge retrieval and SMTP notification verification.

Its principal design boundary is that automation remains deterministic: RAG contributes contextual knowledge, while n8n retains control over validation,
classification, routing, idempotency, ITSM operations and execution outcomes.

The result is an integration prototype with documented failure-handling and recovery behaviour, explicit human-approval boundaries and
evidence-based functional testing.
