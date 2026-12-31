# n8n Workflow Change Log

**Project:** n8n+JSM+RAG Integration
**Workflow:** IT Support Incident Intake, Classification and Routing
**Document:** Workflow Change Log
**Status:** Development history
**Implementation platform:** n8n

---

## 1. Purpose

This document records significant functional, architectural and integration changes made to the n8n workflow during the development of the
n8n+JSM+RAG Integration project.

It provides traceability between the original n8n incident automation implementation and the integrated workflow.

This document records meaningful workflow changes rather than individual debugging operations, test executions or routine node configuration edits.

The original n8n-only implementation and its historical documentation are retained separately under `docs/legacy-n8n/`.
The original workflow JSON is retained under `demos/n8n/`.

## 2. Change History

### CHG-01 — Initial n8n Incident Automation

**Change area:** Core workflow implementation
**Status:** Historical implementation retained

The project initially implemented an IT support incident intake, classification and routing workflow using n8n.

The initial implementation established the workflow foundation for receiving incident requests, validating input, processing incident information
and executing automated routing operations.

The original workflow JSON and associated historical documentation and test evidence have been retained for reference.

**Reason for change:** Establish the initial automation workflow and demonstrate the incident intake and routing process.

### CHG-02 — Introduction of Deterministic Validation and Classification

**Change area:** Request processing and control flow
**Status:** Implemented

The workflow was extended with deterministic request validation and classification logic.

The workflow uses explicit validation and routing conditions rather than allowing an AI-generated recommendation to determine operational actions.

Invalid requests are rejected, while requests requiring manual review are handled through a dedicated terminal response.

**Reason for change:** Establish predictable request handling and prevent incomplete or ambiguous requests from proceeding through automated processing.

### CHG-03 — RAG Knowledge Retrieval Integration

**Change area:** External service integration
**Status:** Implemented

A RAG service was introduced using FastAPI, LangChain, Chroma and LangGraph.

For incident requests, the workflow can invoke the RAG service to retrieve relevant knowledge-base material and provide advisory information.

The RAG service uses a retrieval and analysis graph and returns matching knowledge references or a no-match result.

The workflow also supports continuation when the RAG service is unavailable.

Access requests bypass the RAG retrieval path.

**Reason for change:** Add contextual knowledge retrieval while retaining deterministic workflow control.

**Important design boundary:** RAG output is advisory only. It does not independently determine incident priority, assignment, routing, approval or ticket creation.

### CHG-04 — Jira Service Management Integration

**Change area:** External ITSM integration
**Status:** Implemented

The workflow was extended to create requests in Jira Service Management.

Two request paths were incorporated:

- Incident requests use the configured incident request type.
- Access requests use the configured access-request request type.

The integration maps validated workflow data to the corresponding JSM request fields.

The access-request path includes the required resource, access level, duration and business justification information.

The integration also uses a correlation identifier to support reconciliation between workflow execution records and JSM requests.

**Reason for change:** Extend the automation beyond internal workflow processing and enable ticket creation in an external ITSM platform.

### CHG-05 — Idempotency and Failure-Reconciliation Handling

**Change area:** Reliability and error handling
**Status:** Implemented and functionally tested

Idempotency handling was introduced to prevent duplicate request creation when an incident identifier is submitted more than once.

The workflow maintains execution state and uses the recorded outcome to distinguish completed, failed and potentially ambiguous operations.

The JSM integration includes separate handling for definite creation failures and ambiguous outcomes.

Where a creation request may have succeeded despite an uncertain client response, the workflow attempts reconciliation using the correlation identifier
before treating the operation as complete.

Blind retries of potentially successful JSM creation requests are avoided.

**Reason for change:** Reduce duplicate ticket creation and improve recovery from external API failures and ambiguous responses.

### CHG-06 — SMTP Notification Integration

**Change area:** Notification handling
**Status:** Implemented and functionally tested

SMTP notification handling was incorporated into the workflow.

Mailpit was used as the SMTP testing environment to capture and inspect generated notifications.

The workflow sends notifications following the relevant processing and ticket-creation paths.

Notification handling is configured to allow workflow continuation when the SMTP operation encounters an error.

This continuation behaviour does not constitute a durable notification retry or recovery mechanism.

**Reason for change:** Provide notification capability and validate the generated email content without relying on a production mail service.

### CHG-07 — Access-Request Processing and Approval State

**Change area:** Access-request lifecycle
**Status:** Implemented; approval validation partially verified

The workflow was extended to support access-request submission through the JSM access-request path.

The access-request process validates the required request information and creates the corresponding JSM request.

The workflow records the approval-related state and exposes the request as pending approval where applicable.

JSM approval configuration and the pending-approval state were verified.

Independent approval and rejection by a separate authorised user could not be fully exercised because a second Jira account was unavailable.

**Reason for change:** Extend the incident automation scenario to include access requests and their approval-related lifecycle.

**Limitation:** The configuration and pending state were verified, but the complete multi-user approval and rejection lifecycle was not independently validated.

### CHG-08 — Agent Integration Facade Prototype

**Change area:** Integration extensibility
**Status:** Prototype implemented

An Agent Integration Facade was introduced as an interface-oriented prototype to establish a possible integration boundary for future agent-based capabilities.

The facade demonstrates a potential separation between the existing deterministic workflow and a future agent integration layer.

It does not represent a live agent integration.

**Reason for change:** Establish an architectural extension point without introducing an unvalidated agent dependency into the operational workflow.

**Limitations:**

- No live agent runtime is connected.
- No MCP client or server integration is implemented.
- No agent orchestration is implemented.
- No production authentication or authorisation mechanism for an agent integration is implemented.

The existing deterministic workflow remains responsible for operational decisions and execution.

## 3. Current Workflow Design Boundaries

The implemented workflow retains the following design boundaries:

1. Deterministic validation and routing remain under workflow control.
2. RAG retrieval provides advisory knowledge only.
3. Access requests bypass the RAG retrieval path.
4. JSM is responsible for external request creation and its configured approval process.
5. Idempotency and reconciliation logic reduce the risk of duplicate request creation.
6. SMTP continuation-on-error does not provide durable notification recovery.
7. The Agent Integration Facade remains a prototype rather than a live agent integration.

## 4. Historical Implementation Preservation

The original n8n-only implementation has been retained separately to preserve the project's development history.

The following resources remain available:

- `docs/legacy-n8n/` — Historical n8n-only documentation.
- `demos/n8n/p4-incident-intake-routing.json` — Original workflow JSON.
- `screenshots/n8n_pre_JSM/` — Historical screenshots.
- `test-results/n8n_pre_JSM/` — Historical test evidence.

These resources represent the earlier implementation stage and should not be interpreted as the complete integrated n8n+JSM+RAG workflow.

## 5. Change Management Notes

This document records significant implementation changes at the project level.

For exact code and workflow revision history, refer to Git history.

For test execution outcomes, refer to `test-results/test-results.md` and the associated evidence directories.

For the system architecture and component responsibilities, refer to `docs/architecture.md`.

For JSM request mappings and integration behaviour, refer to `docs/n8n/jsm-integration-design.md`.
