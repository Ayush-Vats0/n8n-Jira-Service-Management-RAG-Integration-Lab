# n8n+JSM+RAG Integration — Platform Comparison

## 1. Purpose

This document records the platform-selection rationale and the responsibilities assigned to the technologies considered or used in the
n8n+JSM+RAG Integration project.

The project explores the integration of workflow automation, IT service management, retrieval-augmented generation (RAG) and notification services within an
IT support incident-intake scenario.

The comparison distinguishes between:

- Platforms implemented and tested.
- Platforms selected for evaluation but not fully integrated.
- Alternative platforms considered and subsequently excluded from the implementation.

Selection does not imply that every platform was integrated or that every capability was validated.

## 2. Project Requirements

The platform selection was guided by the following requirements:

1. Receive and validate IT support requests.
2. Classify and route incidents using deterministic workflow logic.
3. Integrate with an external IT service management platform.
4. Create and track incident and access requests.
5. Use RAG to retrieve relevant knowledge for incident requests.
6. Keep RAG advisory rather than allowing it to control operational decisions.
7. Support access-request handling and a human approval boundary.
8. Maintain execution records and handle duplicate or ambiguous request outcomes.
9. Support email notification and development-time verification.
10. Remain feasible within the available local development environment.

## 3. Selected Platform Architecture

The implementation uses several components with distinct responsibilities.

| Component | Technology | Primary responsibility | Implementation status |
|---|---|---|---|
| Workflow orchestration | n8n | Request intake, validation, classification, routing and integration coordination | Implemented and tested |
| IT service management | Jira Service Management (JSM) | ITSM request creation, request records and configured approval mechanism |
  Integrated and tested; approval lifecycle partially verified |
| RAG service | Python, FastAPI, LangChain, Chroma and LangGraph | Advisory knowledge retrieval for incident requests | Implemented and tested |
| Notification testing | Mailpit | Capture and inspect SMTP notifications during development | Integrated and tested |
| Agent interface prototype | Agent Integration Facade | Demonstrate a potential interface boundary for future agent integration | Prototype only |
| Additional automation platform | Microsoft Power Platform | Selected for evaluation within the project scope | Selected, but not integrated |

The components are not interchangeable. Each has a defined responsibility within the overall architecture.

## 4. Platform Responsibilities and Rationale

### 4.1 n8n — Workflow Orchestration

**Role:** Central workflow orchestration and integration layer.

n8n coordinates the request lifecycle, including:

- Receiving incoming requests.
- Validating request payloads.
- Determining the request category.
- Applying deterministic classification and routing rules.
- Invoking the RAG service for incident requests.
- Preparing and submitting JSM requests.
- Managing idempotency and execution-state records.
- Handling JSM failures and ambiguous outcomes.
- Triggering notification workflows.
- Returning the final workflow response.

n8n was used as the central orchestration platform because the project required a visible, configurable workflow capable of coordinating multiple services
and handling different execution paths.

The workflow retains operational control. RAG provides advisory information but does not make authoritative classification, priority, routing or approval decisions.

**Implementation status:** Implemented and tested.

### 4.2 Jira Service Management — ITSM Platform

**Role:** External IT service management system and record of created requests.

JSM provides the service-request layer for the project.

It is responsible for:

- Receiving incident requests.
- Receiving access requests.
- Creating and maintaining ITSM records.
- Providing request identifiers and lifecycle information.
- Supporting the configured access-request approval mechanism.

Two request types were integrated:

| Request category | Request type ID |
|---|---:|
| Incident | 8 |
| Access request | 2 |

The integration uses correlation information to associate incoming requests with their corresponding JSM records.
This supports duplicate detection and reconciliation when the outcome of a creation request is ambiguous.

JSM was used to demonstrate integration with an external ITSM platform rather than keeping the entire incident lifecycle inside the automation workflow.

**Implementation status:** Integrated and tested. Independent multi-user approval and rejection remain partially verified because a separate approver
account was unavailable.

### 4.3 Python and FastAPI — RAG Service Interface

**Role:** Expose the RAG functionality through an HTTP service.

The RAG component is implemented as a separate Python service using FastAPI.

The service exposes an HTTP interface that allows n8n to submit knowledge-retrieval queries and receive structured responses.

Separating the RAG service from the n8n workflow provides a clear service boundary between workflow orchestration and knowledge retrieval.

The service can be started, stopped and tested independently of n8n.

**Implementation status:** Implemented and tested.

### 4.4 LangChain, Chroma and LangGraph — RAG Components

The RAG implementation uses multiple libraries, each with a distinct responsibility.

| Technology | Responsibility |
|---|---|
| LangChain | Provides components used in the retrieval pipeline |
| Chroma | Stores and retrieves the indexed knowledge-base representations |
| LangGraph | Defines the RAG processing graph |
| Sentence Transformers | Provides the embedding model used for knowledge retrieval |

The implemented graph follows a Retrieve → Analyse → Return sequence.

The knowledge base contains synthetic support documentation identified as KB-001 through KB-007.

The RAG service returns advisory knowledge references where relevant. A relevance threshold is applied to filter retrieved results.

The threshold used in this project is a configuration specific to the synthetic knowledge base and its observed retrieval distances.
It should not be interpreted as a universal confidence or probability measure.

RAG is invoked for incident requests and bypassed for access requests.

**Implementation status:** Implemented and tested within the project's synthetic knowledge-base scope.

### 4.5 Mailpit — SMTP Testing

**Role:** Development-time SMTP capture and inspection.

Mailpit is used to capture outgoing email messages during development and testing.

It allows notification behaviour to be inspected without relying on a production email provider.

The project uses Mailpit to verify that the workflow generates the expected notification after the applicable processing path.

Mailpit is a testing utility, not the project's production email-delivery platform.

The current workflow's SMTP error-continuation behaviour allows execution to continue when notification delivery encounters an error.
It does not provide durable notification queuing or guaranteed delivery.

**Implementation status:** Integrated and tested.

### 4.6 Agent Integration Facade — Prototype Boundary

**Role:** Demonstrate a possible interface boundary for future agent integration.

The Agent Integration Facade is a prototype component included to establish a potential boundary between the existing deterministic workflow and
a future agent-based integration.

It does not represent a live agent integration.

The current project does not implement a production agent runtime, MCP client/server integration, agent orchestration or production-grade authentication
through this facade.

The facade should therefore be understood as an architectural prototype rather than an operational agent platform.

**Implementation status:** Prototype only.

### 4.7 Microsoft Power Platform — Selected for Evaluation

**Role:** Additional automation platform selected within the project scope.

Microsoft Power Platform was selected for evaluation as an additional automation platform.

However, a working integration was not completed because the required subscription was unavailable during the project execution window.

Consequently, the project does not claim a completed Power Automate workflow or a live integration between Power Platform, n8n and JSM.

Its selection is recorded as a platform decision, not as an implemented project component.

**Implementation status:** Selected, not integrated.

## 5. Alternative Platforms Considered

The project also considered other automation and orchestration platforms.

| Platform | General role considered | Project decision |
|---|---|---|
| Workato | Enterprise integration and workflow automation | Dropped from the implementation scope |
| UiPath | Robotic process automation and workflow automation | Dropped from the implementation scope |
| Camunda | Process orchestration and workflow execution | Dropped from the implementation scope |

These platforms were not implemented or tested as part of the final integration.

Their exclusion reflects the project's limited execution window and the decision to focus on a smaller set of technologies that could be configured,
integrated and demonstrated within the available environment.

The project does not claim that the excluded platforms are technically unsuitable or inferior alternatives.

## 6. Responsibility Separation

The architecture deliberately separates operational responsibilities.

| Responsibility | Controlling component |
|---|---|
| Request intake | n8n |
| Payload validation | n8n |
| Deterministic classification | n8n |
| Priority and routing decisions | n8n |
| Advisory knowledge retrieval | RAG service |
| Incident and access request creation | n8n through JSM API |
| ITSM record management | JSM |
| Configured access approval mechanism | JSM |
| Execution-state and idempotency tracking | n8n Data Table and workflow logic |
| Development-time email inspection | Mailpit |

This separation prevents the RAG service from becoming an authoritative operational decision-maker.

It also keeps the workflow's execution and recovery responsibilities distinct from JSM's ITSM record-management responsibilities.

## 7. Deployment and Resource Considerations

The project was developed in a constrained local environment using WSL Ubuntu and Docker.

The available environment had approximately:

- 3.8 GiB reported system memory.
- 4 virtual CPUs.
- An Intel Core i5-5250U processor.

These constraints influenced the implementation and deployment approach.

The n8n and Mailpit services run through Docker Compose, while the RAG service runs separately in a Python virtual environment under WSL.

This arrangement allowed the services to be developed and tested without requiring every component to run in a separate container.

It also made resource usage easier to manage within the available environment.

The resulting deployment is a development and demonstration environment, not a production hosting architecture.

## 8. Selection Summary

The final implementation concentrates on the following technology stack:

- **n8n:** Workflow orchestration.
- **Jira Service Management:** ITSM request management.
- **Python and FastAPI:** RAG service interface.
- **LangChain, Chroma and LangGraph:** RAG implementation.
- **Mailpit:** SMTP testing.
- **Agent Integration Facade:** Prototype interface boundary.

Microsoft Power Platform was selected but not integrated. Workato, UiPath and Camunda were excluded from the final implementation scope.

The selection reflects the project's objective of demonstrating an integrated IT support automation workflow while keeping the architecture understandable,
testable and feasible within the available execution window.

## 9. Scope and Implementation Limitations

The following boundaries should be considered when interpreting the platform comparison:

1. The project is a development and demonstration implementation.
2. Microsoft Power Platform was selected but not integrated.
3. Workato, UiPath and Camunda were not implemented.
4. The Agent Integration Facade is a prototype, not a live agent integration.
5. The RAG knowledge base contains synthetic support documentation.
6. Independent multi-user approval and rejection were not fully validated.
7. Mailpit is used for development-time notification testing, not production email delivery.
8. The deployment has not been validated as a production-scale or high-availability architecture.

## 10. Conclusion

The n8n+JSM+RAG Integration project combines workflow orchestration, ITSM request management, advisory knowledge retrieval and notification testing.

The architecture assigns each technology a defined responsibility and preserves the distinction between deterministic workflow decisions, advisory retrieval
and human approval.

The final platform selection was driven by implementation feasibility, integration requirements, available resources and the project's execution window.

The resulting system demonstrates a multi-component automation architecture while explicitly documenting the platforms that were evaluated, excluded,
selected but not integrated, or implemented and tested.
