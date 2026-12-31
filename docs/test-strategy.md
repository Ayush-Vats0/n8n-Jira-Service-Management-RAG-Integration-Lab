# n8n+JSM+RAG Integration — Test Strategy

## 1. Purpose

This document defines the testing strategy used to verify the n8n+JSM+RAG Integration project.

The strategy covers the testing objectives, test phases, execution environments, test methods, evidence requirements, result classification and
post-publication verification.

The primary objective is to establish that the integrated workflow behaves correctly across its normal processing paths, validation boundaries,
external service interactions and failure-recovery paths.

The strategy also distinguishes functional testing performed before publication from targeted production smoke testing performed after workflow activation.

This document describes the testing methodology. Individual test executions, outcomes and evidence references are maintained separately in the test-results register.

## 2. Testing Objectives

Testing is intended to establish that:

1. Incoming requests are validated before downstream processing.
2. Invalid or incomplete requests are rejected appropriately.
3. Incident and access-request paths follow their respective processing logic.
4. Incident classification, priority and routing remain deterministic.
5. RAG retrieval provides advisory information without controlling operational decisions.
6. Access requests bypass RAG retrieval.
7. Valid requests are submitted to the correct JSM request type.
8. Duplicate requests are handled without creating duplicate JSM records.
9. Definite JSM failures are normalized and recorded.
10. Ambiguous JSM creation outcomes are reconciled before another creation attempt.
11. Execution-state records reflect the actual processing outcome.
12. SMTP notifications are generated and can be inspected during testing.
13. RAG unavailability does not unnecessarily prevent the incident workflow from completing.
14. Human approval boundaries and implementation limitations are documented accurately.
15. The integrated system behaves consistently across its tested execution paths.

## 3. Testing Scope

### 3.1 In Scope

The testing scope includes:

- Request intake and payload validation.
- Required-field and field-type validation.
- Manual-review handling.
- Incident classification and routing.
- Incident priority and escalation behaviour.
- RAG retrieval and relevance filtering.
- RAG no-match and weak-match behaviour.
- RAG service unavailability and fallback handling.
- Access-request validation and creation.
- Access-request RAG bypass.
- JSM request creation and response handling.
- Idempotency and duplicate detection.
- Definite JSM failure handling.
- Ambiguous outcome reconciliation.
- Execution-state updates.
- SMTP notification behaviour.
- Configured JSM approval state and its verification limitations.
- Workflow-level integration and regression checks.

### 3.2 Out of Scope

The following are not established by the current testing programme:

- Production-scale load and stress testing.
- High-availability and disaster-recovery validation.
- Production email-provider delivery guarantees.
- Durable SMTP retry and dead-letter processing.
- Full independent multi-user approval and rejection validation.
- Security penetration testing.
- Formal verification of workflow correctness.
- Production agent-runtime or MCP integration.
- Production-grade monitoring and alerting.
- Validation across multiple independent JSM tenants.
- Comprehensive testing of every possible network failure mode.

The absence of these tests must not be interpreted as proof that the corresponding capabilities are reliable or production-ready.

## 4. Test Environments

### 4.1 Local Development Environment

Functional testing is performed in the local WSL development environment.

The principal components are:

| Component | Test environment |
|---|---|
| Operating system | Ubuntu 26.04.1 LTS under WSL |
| Workflow platform | n8n running in Docker |
| ITSM platform | External Jira Service Management instance |
| RAG service | FastAPI application running under WSL |
| Vector storage | Local Chroma store |
| SMTP testing | Mailpit |
| Workflow persistence | n8n Data Table and configured persistent storage |

The environment is resource-constrained. Testing is therefore performed with attention to available memory and CPU resources.

### 4.2 Functional Test Webhook

Functional tests use the n8n Test Webhook URL.

This allows individual scenarios to be executed against the workflow in its development and testing state without treating the test executions as production
smoke tests.

The Test Webhook URL is used for the planned functional test suite and associated regression checks.

Test payloads are maintained separately so that scenarios can be repeated consistently.

### 4.3 Production Smoke-Test Environment

After the workflow is published and activated, a separate set of targeted production smoke tests is performed.

These tests use the active production-facing webhook endpoint and verify that the published workflow is operational.

Production smoke testing is not a repeat of the complete functional test suite.

Its purpose is to establish that the deployed workflow can receive and process representative requests through the active endpoint.

The functional test results and production smoke-test results must remain distinguishable in the test register and supporting evidence.

## 5. Testing Phases

The testing programme is divided into readiness verification, functional testing, publication and production smoke testing.

### 5.1 Phase 0 — Pre-Test Readiness

The readiness phase establishes that the required components and test environment are available before functional execution.

Readiness verification includes applicable checks for:

- Repository and workflow preparation.
- Docker and n8n availability.
- Required external service configuration.
- RAG service availability.
- Connectivity between the Docker environment and WSL-hosted services.
- Test payload and evidence preparation.

Readiness checks are recorded separately from functional test executions.

Some readiness activities are internal preparation checks and are not included in the public execution summary.

### 5.2 Phase 1 — Functional Testing

Functional testing verifies the individual processing paths and their expected outcomes.

The principal test categories are:

| Category | Testing focus |
|---|---|
| Input validation | Required fields, invalid structures and invalid field types |
| Request handling | Incident and access-request processing |
| Classification | Deterministic classification, priority and routing |
| RAG retrieval | Relevant results, no-match behaviour and advisory references |
| RAG resilience | Graceful behaviour when the RAG service is unavailable |
| JSM integration | Request creation, response handling and field mapping |
| Idempotency | Duplicate detection and completed-request handling |
| Failure handling | Definite JSM failures and normalized error responses |
| Reconciliation | Recovery of ambiguous JSM creation outcomes |
| Notifications | SMTP message generation and inspection |
| Access control boundary | Access-request approval configuration and its verification limitations |

Functional scenarios are executed individually or in controlled sequences where the test depends on a previously established state.

The result of each execution is recorded with its execution identifier and corresponding evidence.

### 5.3 Phase 2 — Integration and Regression Verification

Integration and regression verification checks that the principal components continue to behave correctly when combined.

This phase focuses on cross-component behaviour rather than treating each service independently.

Examples include:

- Valid incident intake followed by classification, RAG retrieval, JSM creation and notification.
- Incident processing when RAG is unavailable.
- Access-request creation without invoking RAG.
- JSM failure handling without reporting false success.
- Recovery of a JSM record after an ambiguous creation outcome.
- Correct final execution-state updates.
- Preservation of the expected workflow response.

Regression checks are particularly important when changes to one workflow branch could affect shared processing or response logic.

A successful individual node execution does not, by itself, establish that the complete integration path is correct.

### 5.4 Phase 3 — Publication and Production Smoke Testing

After functional testing and documentation review, the workflow is published and activated.

A separate targeted smoke-test suite is then executed against the active endpoint.

The smoke-test objectives are to verify:

1. The active endpoint is reachable.
2. A representative valid request is accepted.
3. The workflow executes through the expected primary path.
4. The external JSM integration remains operational.
5. The final response is consistent with the expected outcome.
6. The applicable execution record is updated.
7. The notification path behaves as configured.

The production smoke-test suite is intentionally smaller than the functional test suite.

It must not introduce unnecessary duplicate creation or destructive test activity into the active environment.

The exact smoke-test cases and their outcomes are recorded separately from the earlier functional executions.

## 6. Test Execution Methodology

### 6.1 Test Payloads

Test payloads are maintained as separate files within the repository.

Each payload represents a defined test scenario and provides a repeatable input for the workflow.

The payload should contain the required fields for its intended scenario.

Where a test deliberately uses an invalid or incomplete value, that condition must be documented as part of the scenario rather than silently
corrected before execution.

### 6.2 Execution Identifiers

Functional executions use identifiers in the `INC-##` format.

These identifiers associate a particular execution with its payload, logs, screenshots and observed result.

The test register may use a separate test-case identifier, such as `T##`, to identify the logical test case.

The two identifiers serve different purposes:

- Test-case identifiers identify the scenario or requirement being verified.
- Execution identifiers identify an actual run of that scenario.

A test case may have more than one execution when an initial attempt fails, a configuration is corrected or a regression check is performed.

Earlier attempts must be retained where they provide relevant evidence of the debugging or correction process.

### 6.3 Execution Procedure

The general execution procedure is:

1. Identify the test case and intended execution identifier.
2. Review the expected outcome and test prerequisites.
3. Verify the required service state.
4. Confirm that the correct test payload is being used.
5. Execute the payload through the n8n Test Webhook URL.
6. Record the HTTP response and relevant execution output.
7. Inspect the n8n execution trace.
8. Inspect the n8n Data Table where execution-state verification is required.
9. Inspect JSM when request creation or reconciliation is part of the scenario.
10. Inspect Mailpit when notification behaviour is part of the scenario.
11. Inspect RAG service logs when retrieval or RAG bypass is being verified.
12. Capture the relevant evidence.
13. Compare the observed behaviour with the expected result.
14. Record the outcome and any deviations.

A test should not be marked as passed solely because the HTTP response appears successful.

The relevant downstream effects must also be verified when they are part of the scenario.

## 7. Verification and Evidence Requirements

### 7.1 HTTP Response Evidence

The HTTP response is used to verify the workflow's externally visible behaviour.

Evidence may include:

- HTTP status code.
- Response body.
- Execution or correlation identifier.
- Returned request category.
- Classification and routing information.
- JSM creation result.
- Error or reconciliation status.

### 7.2 n8n Execution Evidence

The n8n execution trace is used to inspect the internal workflow path.

It helps establish:

- Which branches executed.
- Whether a node was skipped.
- Whether the expected service was invoked.
- Whether an error branch was followed.
- Whether the workflow reached the intended terminal path.

For branch-specific tests, the execution trace should demonstrate the expected path rather than relying only on the final response.

### 7.3 Data Table Evidence

The n8n Data Table is inspected where idempotency and execution-state behaviour are under test.

Relevant observations include:

- Correlation identifier.
- Execution status.
- Stored JSM issue information.
- Failure details.
- Reconciliation state.
- Whether duplicate processing created an additional record.

Intermediate states such as `PROCESSING` must be interpreted in the context of the complete execution.

They should not be mistaken for the final execution state when downstream nodes are responsible for updating the record.

### 7.4 JSM Evidence

JSM is inspected when the scenario involves request creation, request-field mapping or reconciliation.

Evidence may include:

- Created request key and issue identifier.
- Request type.
- Submitted field values.
- Correlation identifier.
- Approval status.
- Whether an additional request was created unexpectedly.

The existence of a JSM record is important evidence for successful creation.

An HTTP response alone is insufficient when the scenario requires confirmation of the external record.

### 7.5 SMTP Evidence

Mailpit is inspected when notification behaviour is part of the test.

Evidence may include:

- Message presence.
- Recipient.
- Subject.
- Relevant message content.
- Association with the test execution.

SMTP message capture verifies the development-time notification path.

It does not establish production email delivery guarantees.

### 7.6 RAG Evidence

RAG-specific tests may require:

- RAG service health output.
- Query execution logs.
- Retrieved knowledge references.
- Relevance-distance values.
- No-match results.
- Evidence that the RAG service was unavailable.
- Evidence that an access-request execution bypassed RAG.

For a bypass test, the absence of a RAG query in the service log should be considered alongside the n8n execution trace.

The RAG service should be healthy before a test intended to prove that a workflow branch deliberately avoids invoking it.

## 8. Evidence Storage and Naming

Test evidence is maintained within the repository.

The evidence structure separates test payloads, execution results, error logs and screenshots.

The principal evidence categories are:

| Evidence type | Purpose |
|---|---|
| Test payloads | Reproducible scenario inputs |
| Execution logs | HTTP output and relevant execution details |
| Error logs | Failed attempts and error-handling evidence |
| Screenshots | Visual evidence from n8n, JSM and Mailpit |
| Test register | Consolidated test-case outcomes and evidence references |

Execution evidence should be associated with its corresponding execution identifier.

When a scenario has multiple attempts, the evidence should preserve the chronology and distinguish unsuccessful attempts from the final successful execution.

Existing historical n8n-only evidence is retained separately from the current JSM-integrated test evidence.

Evidence directories must not be renamed or reorganized without updating the corresponding references in scripts and documentation.

Any scripts used to reproduce tests must be checked for their expected directory paths before execution in another environment.

## 9. Test Result Classification

Each test case must have a result that accurately represents the evidence collected.

The following classifications are used:

| Status | Meaning |
|---|---|
| PASS | The expected behaviour was demonstrated and supported by sufficient evidence |
| FAIL | The observed behaviour did not satisfy the expected result |
| BLOCKED — PARTIALLY VERIFIED | Some required behaviour was verified, but a dependency or constraint prevented complete validation |
| NOT TESTED | The test was not executed or sufficient evidence was not collected |
| REDUNDANT | The test does not require a separate execution because its intended behaviour is already demonstrated by another documented test |

A redundant test must retain traceability to the test that provides the relevant evidence.

A blocked or partially verified test must not be reported as a full pass.

A test that was not executed must remain explicitly identified as not tested.

Where an initial attempt fails but a corrected attempt passes, both attempts should remain traceable.
The final test-case disposition should explain which execution provides the passing evidence.

## 10. Failure and Recovery Testing

Failure scenarios are tested deliberately using controlled conditions.

Examples include:

- Invalid request payloads.
- Missing required information.
- RAG service unavailability.
- Definite JSM API failure.
- Ambiguous JSM creation outcome.
- Duplicate request identifiers.
- Notification errors.

Controlled failure testing should be isolated from unrelated executions.

Temporary configuration changes made to simulate failures must be restored after the test.

The evidence should distinguish between:

- A deliberately simulated failure.
- An actual service outage.
- A client-side error.
- An external service response.
- A failure caused by test configuration.

For example, the ambiguous JSM outcome test used a simulated client-side timeout after successful creation.
It demonstrated reconciliation behaviour under that simulated condition, not every possible network interruption.

Failure testing must not result in a false success state or an uncontrolled duplicate JSM request.

## 11. Test Data and Environment Control

Tests may interact with persistent systems, including the n8n Data Table and JSM.

Therefore, test data must be managed deliberately.

The following controls apply:

1. Use unique execution identifiers where a new request is intended.
2. Reuse an identifier only when the scenario specifically tests duplicate detection or reconciliation.
3. Verify the existing execution state before repeating a creation scenario.
4. Confirm whether a JSM record already exists before retrying an ambiguous request.
5. Do not blindly repeat a JSM creation operation when its previous outcome is unresolved.
6. Record any deliberate deletion or reset of test data.
7. Preserve evidence from failed and corrected attempts.
8. Restore temporary test configurations after controlled failure testing.

Deleting a JSM record or Data Table entry changes the test environment and may affect the reproducibility of earlier scenarios.

Such changes should be recorded when they affect subsequent test execution.

## 12. Functional Testing and Production Smoke Testing Separation

Functional testing and production smoke testing serve different purposes.

| Aspect | Functional testing | Production smoke testing |
|---|---|---|
| Workflow state | Test Webhook / development workflow | Published and active workflow |
| Objective | Verify defined scenarios and processing behaviour | Verify basic operation after publication |
| Coverage | Broad scenario coverage | Small, targeted coverage |
| Failure injection | Controlled failure scenarios where applicable | Avoid unnecessary disruptive failure injection |
| Test data | Dedicated test scenarios and identifiers | Controlled production-facing smoke-test data |
| Evidence | Functional execution logs and supporting system evidence | Separate production smoke-test evidence |
| Result reporting | Functional test register | Production smoke-test results |

Passing functional tests does not automatically establish that the published workflow is operating correctly.

Likewise, a successful production smoke test does not replace the detailed functional test suite.

Both forms of verification are required for a complete project handover.

## 13. Known Testing Limitations

The current testing programme has several limitations:

1. The test environment is a local development deployment.
2. The RAG knowledge base contains synthetic support documentation.
3. The RAG relevance threshold was evaluated against the project's configured knowledge base, not a general-purpose production corpus.
4. Independent multi-user approval and rejection were not fully validated because a separate approver account was unavailable.
5. The ambiguous JSM outcome test used a simulated client-side timeout.
6. SMTP testing uses Mailpit rather than a production email provider.
7. Production-scale load, stress and resilience testing were not performed.
8. The project does not claim formal verification of the workflow.
9. The test results apply to the configurations and environment used during execution.

These limitations must be considered when interpreting the final test results.

## 14. Test Register and Traceability

The detailed execution register is maintained separately at:

`test-results/test-results.md`

The register records the individual test cases, execution references, outcomes and evidence locations.

The register is the authoritative summary of test disposition for the repository.

Supporting evidence remains in the associated test-result and screenshot directories.

The register must preserve the distinction between logical test-case identifiers and individual execution identifiers.

It must also distinguish functional testing from production smoke testing.

Any change to a test result should be supported by the corresponding execution evidence and reflected in the register.

## 15. Completion Criteria

The functional testing phase is considered ready for closeout when:

1. The planned functional scenarios have been executed or explicitly dispositioned.
2. Failed tests have documented outcomes and relevant evidence.
3. Blocked and partially verified tests have their limitations recorded.
4. Untested scenarios remain clearly identified.
5. Redundant scenarios retain traceability to the evidence that covers them.
6. Relevant execution evidence is stored and referenced.
7. Test payloads and supporting scripts are retained.
8. The final test register accurately reflects the execution evidence.
9. The documentation does not claim capabilities beyond those demonstrated.

Publication and production smoke testing are separate subsequent activities.

The overall project should not be described as having completed production verification until the active workflow has undergone its targeted smoke tests.

## 16. Conclusion

The testing strategy for n8n+JSM+RAG Integration combines functional scenario testing, integration verification, controlled failure testing and post-publication
smoke testing.

It uses evidence from the workflow execution, external ITSM records, execution-state storage, RAG service and SMTP capture environment to verify the behaviour
of the integrated system.

The strategy emphasizes traceability, reproducibility and accurate reporting of limitations.

The distinction between demonstrated behaviour, partial verification and untested capabilities is maintained so that the final project documentation reflects
the actual implementation and its verified boundaries.
