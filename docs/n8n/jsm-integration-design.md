# n8n+JSM+RAG Integration — Jira Service Management Integration Design

## 1. Purpose

This document describes the Jira Service Management (JSM) integration implemented in the n8n+JSM+RAG Integration project.

The integration connects the n8n workflow with Jira Service Management to create and manage ITSM requests originating from the incident-intake and access-request
workflows.

It documents:

- JSM request types and processing paths.
- Request payload preparation and field mapping.
- Correlation and idempotency.
- Request-creation success and failure handling.
- Ambiguous outcome reconciliation.
- Execution-state management.
- Notification integration boundaries.
- Known implementation limitations.

The integration is designed to keep ITSM operations under deterministic workflow control.

## 2. Integration Overview

n8n acts as the integration orchestrator. It validates and processes incoming requests, prepares the appropriate JSM payload and submits it through the JSM REST API.

Two JSM request types are supported:

| Request category | JSM request type ID | Workflow path |
|---|---:|---|
| Incident | 8 | Incident validation, classification, RAG advisory retrieval and JSM creation |
| Access request | 2 | Access-specific validation, RAG bypass and JSM creation |

The two request types share the broader integration and execution-state mechanisms, but their payloads and required fields differ.

RAG is used only for incident requests. It does not determine whether a JSM request should be created,
nor does it control the request's final classification or priority.

## 3. Integration Responsibilities

### 3.1 n8n Responsibilities

n8n is responsible for:

1. Receiving the incoming request.
2. Validating the payload.
3. Identifying the request category.
4. Applying deterministic classification and routing rules.
5. Invoking RAG for incident requests where applicable.
6. Preparing the JSM request payload.
7. Submitting the request to JSM.
8. Interpreting the JSM response.
9. Recording the execution outcome.
10. Handling definite failures and ambiguous outcomes.
11. Triggering the configured notification path.
12. Returning the workflow response.

### 3.2 Jira Service Management Responsibilities

JSM is responsible for:

- Accepting valid service requests.
- Creating the corresponding ITSM records.
- Maintaining request identifiers and lifecycle information.
- Supporting the configured access-request approval mechanism.
- Exposing request information for subsequent verification and reconciliation.

JSM remains the system of record for the created ITSM requests.

## 4. Request Types

### 4.1 Incident Request — Request Type 8

Incident requests follow the incident-processing branch.

The workflow performs validation and deterministic classification before preparing the JSM request.

The incident path can also invoke the RAG service to retrieve advisory knowledge references.

The retrieved references may be included in the downstream incident context, but they do not replace the deterministic
classification and routing decisions made by n8n.

### 4.2 Access Request — Request Type 2

Access requests follow a separate processing branch.

The workflow validates the access-specific information and prepares the JSM access request.

The required information includes:

| Field | Purpose |
|---|---|
| System / Resource | Identifies the system or resource for which access is requested |
| Access Level | Identifies the requested permission level |
| Request Duration | Defines the requested access period |
| Business Justification | Explains the business requirement for access |

The access-request path bypasses RAG retrieval.

The workflow creates the JSM request and allows the configured JSM approval mechanism to govern the approval lifecycle.

## 5. JSM Access-Request Field Mapping

The following custom fields were configured and used for the access-request integration.

| JSM field | Custom field ID | Purpose |
|---|---|---|
| Incident ID / correlation identifier | `customfield_10058` | Correlates the incoming request with the JSM record |
| System / Resource | `customfield_10061` | Requested system or resource |
| Access Level | `customfield_10062` | Requested access permission |
| Business Justification | `customfield_10063` | Business reason for the request |
| Request Duration | `customfield_10064` | Requested access duration |

The tested configuration included:

- Access Level: Read - Only, option ID `10036`.
- Request Duration: 90 Days, option ID `10041`.

These option identifiers are specific to the configured JSM request form. They should not be treated as universal JSM identifiers.

The custom-field mapping was validated during the access-request integration tests.

### 5.1 Correlation Field Requirement

The correlation identifier is important for idempotency and reconciliation.

During the initial access-request integration test, JSM rejected the request because the Incident ID field mapped to `customfield_10058` was
not included in the configured Request admin access form.

The JSM request form was corrected to include that field.

The subsequent corrected execution successfully created the access request.

This demonstrated that the API payload, JSM request form and custom-field configuration must remain consistent.

## 6. Correlation and Idempotency

### 6.1 Purpose

The integration uses an incoming incident identifier as a correlation value to associate the original request with its downstream execution and JSM record.

The same identifier is used to support duplicate detection and reconciliation.

The workflow maintains an execution record in the n8n Data Table.

The record allows the workflow to distinguish between previously completed requests, failed executions and requests that are still
being processed or require reconciliation.

### 6.2 Idempotency Behaviour

The intended behaviour is:

| Existing execution state | Expected behaviour |
|---|---|
| No matching record | Begin processing and establish an execution record |
| PROCESSING | Treat the request as an in-progress execution and apply the configured duplicate/in-progress handling |
| COMPLETED | Return the already-completed outcome without creating another JSM request |
| FAILED | Follow the configured failure-handling path |
| REQUIRES_RECONCILIATION | Investigate the JSM outcome before considering another creation attempt |

The completed-request duplicate test demonstrated that reusing an already-completed incident identifier returned an `already_completed` response
without creating another JSM issue or another execution record.

### 6.3 Execution-State Management

The integration uses execution-state updates to record the outcome of JSM processing.

The principal states relevant to this integration include:

- `PROCESSING`
- `COMPLETED`
- `FAILED`
- `REQUIRES_RECONCILIATION`

The workflow must not mark a request as successfully completed unless it has sufficient evidence that JSM created the corresponding
request and the resulting issue information has been recovered.

An intermediate `PROCESSING` record observed during an n8n execution is not necessarily the final state.
The downstream success or failure path is responsible for applying the appropriate final update.

## 7. JSM Request-Creation Success Path

The successful JSM creation path performs the following logical operations:

1. Prepare the request-specific payload.
2. Submit the request through the appropriate JSM API operation.
3. Receive the JSM response.
4. Restore the original incident or access-request context.
5. Extract the returned JSM issue identifier and issue key.
6. Update the idempotency record to reflect successful completion.
7. Prepare the final success response.
8. Continue to the configured notification and response path.

The incident and access-request paths have separate request preparation and context-restoration stages.

They converge on shared success-handling logic where appropriate.

### 7.1 Success Validation

The workflow requires the JSM response to contain the issue information needed by downstream processing.

If the response is missing the expected `issueKey` or `issueId`, the success path must not mark the request as completed.

This protects the execution record from representing an incomplete or unverified JSM creation as successful.

## 8. Definite JSM Failure Handling

A definite JSM failure occurs when the integration receives a failure response that establishes that the request was not successfully created.

The workflow follows a normalized error-handling path.

The general sequence is:

1. Receive the JSM failure.
2. Preserve the original request context.
3. Normalize the integration error.
4. Record the failure details.
5. Update the execution record to `FAILED`.
6. Prepare the appropriate failure response.
7. Return the result through the workflow response path.

The failure path must not report successful JSM creation.

### 8.1 Failure-Test Method

The definite-failure scenario was tested by temporarily configuring an invalid JSM endpoint.

The resulting integration failure was processed through the failure branch.

The test verified the normalized failure response and the failed execution state, without creating a corresponding JSM issue.

The original endpoint was restored after the test.

The invalid endpoint was a controlled test condition, not the intended production endpoint.

## 9. Ambiguous Outcome and Reconciliation

### 9.1 Why Reconciliation Is Necessary

An API request can be accepted and processed by JSM even when the client does not receive the expected response.

For example, the client may encounter a timeout after the server has already created the request.

A missing or unsuccessful client response therefore does not necessarily establish that JSM creation failed.

Blindly repeating the creation operation could create a duplicate ITSM request.

The integration therefore treats ambiguous outcomes differently from definite failures.

### 9.2 Reconciliation Mechanism

The workflow uses the correlation identifier stored in `customfield_10058` to investigate whether the corresponding JSM request already exists.

The logical sequence is:

1. Submit the JSM creation request.
2. Encounter an ambiguous client-side outcome.
3. Mark the execution as requiring reconciliation.
4. Search JSM using the correlation identifier.
5. Determine whether the corresponding request exists.
6. If a matching request is found, recover its issue key and issue ID.
7. Update the execution record to `COMPLETED`.
8. Continue with the normal downstream success path.

A new creation attempt must not be made blindly while the original outcome remains unresolved.

### 9.3 Verification Boundary

The project tested ambiguous-outcome handling by simulating a client-side timeout after the successful JSM creation operation.

The reconciliation process recovered the corresponding JSM record using the correlation field and updated the execution state.

This demonstrated the reconciliation behaviour under the simulated condition.

It should not be described as a test of every possible network failure mode or a literal interruption of the underlying network connection.

## 10. Notification Integration Boundary

After the JSM processing path reaches its applicable downstream stage, the workflow can trigger the configured SMTP notification.

Mailpit is used to capture and inspect messages during development and testing.

The notification path is separate from the JSM request-creation operation.

The current workflow's SMTP error-continuation configuration allows execution to continue when notification delivery encounters an error.

This does not establish:

- Durable notification queuing.
- Guaranteed email delivery.
- Automatic retry with backoff.
- A dead-letter notification queue.
- Independent notification recovery.

A successful JSM request and a successful SMTP notification are separate outcomes and should be evidenced separately.

## 11. Access-Request Approval Boundary

The access-request workflow uses the configured JSM approval mechanism.

The integration successfully created an access request and the JSM interface displayed the request in a pending-approval state.

However, independent multi-user approval and rejection were not fully tested.

The available Jira account was also the requester, and the configured approval mechanism did not permit the requester to approve their own request.
A second independent approver account was unavailable.

Consequently, the project verified the approval configuration and pending state, but not the complete independent approval/rejection lifecycle.

The access-request integration must not be described as having fully validated multi-user approval.

## 12. Integration Test Coverage

The following executions provide evidence for the principal JSM integration behaviours.

| Execution ID | Scenario | Outcome |
|---|---|---|
| INC-03 | Incident classification, routing and JSM creation | PASS |
| INC-07 | Service outage classification, escalation and JSM creation | PASS |
| INC-08 | Definite JSM failure handling | PASS |
| INC-09 | Ambiguous outcome and reconciliation | PASS |
| INC-10 | Relevant RAG retrieval followed by JSM creation | PASS |
| INC-11 | No-match / weak-match RAG behaviour followed by JSM creation | PASS |
| INC-12 | RAG unavailable fallback followed by JSM creation | PASS |
| INC-13 | Access-request creation with corrected JSM form configuration | PASS |
| INC-14 | Access-request path bypassing RAG | PASS |
| T15 | Native approval configuration and limitation | BLOCKED — PARTIALLY VERIFIED |

The test register and the corresponding evidence directories remain the authoritative record of individual execution results.

The table above is a concise integration coverage summary, not a replacement for the detailed test evidence.

## 13. Known Limitations

The current integration has the following limitations:

1. The JSM integration is a project demonstration and has not been established as a production ITSM integration.
2. The request-type and custom-field identifiers are specific to the configured JSM environment.
3. The correlation and reconciliation mechanism depends on the configured JSM field and its availability in the request form.
4. The ambiguous-outcome scenario used a simulated client-side timeout.
5. Independent multi-user approval and rejection remain unverified.
6. SMTP verification uses Mailpit rather than a production mail provider.
7. The workflow does not implement a durable notification retry subsystem.
8. Production-grade secret management, monitoring and operational recovery are outside the demonstrated implementation.

## 14. Design Summary

The JSM integration provides a controlled connection between n8n workflow processing and external ITSM request management.

The design separates incident and access-request processing while maintaining shared execution-state and recovery mechanisms.

Its key reliability features are correlation-based duplicate detection, explicit execution-state management,
normalized failure handling and reconciliation of ambiguous creation outcomes.

The integration also preserves the boundary between automated processing and human approval.

The resulting implementation demonstrates practical ITSM integration patterns without claiming production-grade resilience or a
fully validated multi-user approval lifecycle.
