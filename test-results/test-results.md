# n8n+JSM+RAG Integration — Test Results

**Project:** n8n+JSM+RAG Integration
**Workflow:** IT Support Incident Intake, Classification and Routing
**Register version:** Revised from v1.4, 29 December 2026
**Testing environment:** Ubuntu WSL, Docker-based n8n, Jira Service Management, FastAPI RAG service and Mailpit
**Functional test endpoint:** n8n Test Webhook

---

## 1. Purpose

This document records the consolidated functional test outcomes for the n8n+JSM+RAG Integration project.

It summarizes the selected validation scenarios, their execution identifiers, observed outcomes, supporting evidence and known limitations.

The register uses `INC-*` identifiers for actual test executions and their evidence references. The sole exception is **T15**, retained for the native
JSM approval test because it is a partially verified test case rather than a completed incident execution.

JSM issue keys and issue IDs are external ticket references. They are not test execution identifiers.

The project used a reduced, risk-based validation scope of 18 consolidated test entries.

| Result | Count |
|---|---:|
| PASS | 14 |
| FAIL | 0 |
| BLOCKED — PARTIALLY VERIFIED | 1 |
| NOT TESTED | 0 |
| REDUNDANT — COVERED BY EXISTING EXECUTIONS | 3 |
| **Total register entries** | **18** |

The executed scenarios demonstrate the selected incident intake, validation, classification, RAG, JSM, idempotency, reconciliation,
notification and access-request paths.

The native approval test remains partially verified. The RAG advisory-only boundary and critical-path regression are covered by existing
executions rather than separate consolidated test runs.

## 2. Consolidated Test Results

### 2.1 Incident Intake, Validation and Classification

| Execution reference | Scenario | Result | Evidence / observation |
|---|---|---|---|
| INC-01 | Unclassified incident → manual review | PASS | P4-INC-01-002 returned HTTP 202 and terminated in manual review. No JSM ticket, SMTP notification or idempotency record was created. |
| INC-02 | Missing mandatory field | PASS | P4-INC-02-001 returned HTTP 400. The missing description was identified and downstream ticket/email creation did not occur. |
| INC-04 / INC-05 | Malformed structure and invalid field type | PASS | INC-04 used an array instead of an object. INC-05 supplied a numeric description. Both returned HTTP 400 and validation evidence was captured. |
| INC-03 | Performance classification and routing | PASS | P4-INC-03-001 returned HTTP 201. Classification was Performance, priority Medium, assignment Application Support. JSM ITSMP4-16 / issue ID 10018 and Mailpit receipt were verified. |
| INC-07 | Service Outage classification and escalation | PASS | P4-INC-07-001 returned HTTP 201. Service Outage, High priority, Platform Operations, human review and immediate escalation were confirmed. JSM ITSMP4-18 / issue ID 10020 was created and the urgent email was received. |

**Evidence notes:**

- The INC-07 script, payload, response, execution evidence and external records consistently identify the Service Outage classification and escalation scenario.
- The INC-04 and INC-05 cases are grouped under one consolidated validation entry. Their individual execution evidence remains separate.
- The historical INVALID_SOURCE test is not treated as a valid negative test because the documented input contract does not define a source allowlist.

### 2.2 Idempotency and JSM Reliability

| Execution reference | Scenario | Result | Evidence / observation |
|---|---|---|---|
| INC-03 (duplicate check) | Duplicate incident identifier | PASS | Reusing the completed incident identifier returned HTTP 200 with `already_completed`. Existing JSM identifiers were returned; no second JSM issue or additional Data Table record was created. |
| INC-08 | Definite JSM API failure | PASS | A controlled definite API failure was normalized. The workflow did not report false completion, and no unintended JSM ticket was created. |
| INC-09 | Ambiguous creation and reconciliation | PASS | A simulated post-success client timeout was reconciled using `customfield_10058`. Existing issue ITSMP4-19 / issue ID 10021 was recovered, the Data Table reached COMPLETED, and Mailpit receipt was verified. |

**Evidence notes:**

- The exact P4 execution identifier for INC-08 was not transcribed in the available handover checkpoint.
  The execution and supporting evidence should be retained without inventing an identifier.
- INC-09 used a simulated client-side timeout after successful creation. It does not represent a literal network interruption or prove
  recovery from every possible network failure.
- The reconciliation logic is intended to prevent blind retries of potentially successful JSM creation requests.

### 2.3 RAG Retrieval and Resilience

| Execution reference | Scenario | Result | Evidence / observation |
|---|---|---|---|
| INC-10 | Relevant knowledge retrieval | PASS | P4-INC-10-003 returned HTTP 201. Relevant RAG retrieval was observed in the integrated execution. Classification was Performance / Medium / Application Support. JSM ITSMP4-22 / issue ID 10024 was created. |
| INC-11 | No-match / weak-match behaviour | PASS | P4-INC-11-001 returned HTTP 201. The unrelated query produced `NO_MATCHES` with zero accepted references. Deterministic classification, JSM creation and notification continued. |
| INC-12 | RAG unavailable fallback | PASS | P4-INC-12-001 was executed with the RAG service deliberately stopped. The workflow continued, returned HTTP 201, created JSM ITSMP4-24 / issue ID 10026 and delivered the Mailpit notification. |
| INC-10-004 | KBA references in incident email | PASS | The post-filter email regression verified that relevance-filtered knowledge references were propagated into the received Mailpit email. This was a regression sub-test associated with INC-10, not a separate incident creation scenario. |

**RAG relevance-filtering note:**

The configured cosine-distance threshold is `MAX_DISTANCE=0.60`. Lower cosine distance indicates greater similarity.

The threshold was calibrated against the project's synthetic knowledge base and query set.
The recorded component calibration was 15/15 expected outcomes: 10 primary cases and 5 edge cases.

This threshold is specific to the demonstration corpus. It is not a universal semantic relevance boundary or a probability/confidence score.

### 2.4 Redundant Integrated Scenario

| Execution reference | Scenario | Result | Evidence / observation |
|---|---|---|---|
| INC-12 (covered; redundant) | RAG failure with JSM and email success | REDUNDANT — COVERED BY INC-12 | INC-12 already demonstrated RAG unavailability, successful JSM creation and Mailpit notification delivery. No additional incident was created solely to repeat the same acceptance criteria. |

This entry remains in the register for traceability. It is not counted as an independent test execution.

### 2.5 Access Requests and Approval

| Execution reference | Scenario | Result | Evidence / observation |
|---|---|---|---|
| INC-13 | Access request creation and required fields | PASS | P4-INC-13-002 returned HTTP 201. Request type 2 was created as ITSMP4-26 / issue ID 10029. System/Resource, Access Level, Request Duration and Business Justification were persisted. |
| INC-14 | Access path bypasses RAG | PASS | P4-INC-14-001 returned HTTP 201. Access request ITSMP4-27 / issue ID 10030 was created. The n8n execution path bypassed RAG, and the Uvicorn log showed no `/rag/query` request during the execution. |
| T15 | Native JSM approval configuration and limitation | BLOCKED — PARTIALLY VERIFIED | The native approval configuration and Waiting for approval state were visible on ITSMP4-27. Independent approval/rejection by another authorised user could not be tested because only one Jira account was available. |

**INC-13 correction history:**

The first attempt, P4-INC-13-001, failed because the correlation field `customfield_10058` was not available on the configured access-request form.

The JSM request form was corrected to include the field. The second attempt, P4-INC-13-002, passed. Both attempts and their evidence should be retained.

**T15 approval limitation:**

Jira displayed the request as Waiting for approval and required one approval. No approver could be added because the only available Jira account was the
requester, who was excluded from approving their own request.

Power Automate was not adopted because the required subscription was unavailable.

Therefore, configuration and pending state were verified, but independent multi-user approval and rejection were not validated.
The limitation paragraph is retained in the test-results evidence.

## 3. Cross-Cutting Scenarios Covered by Existing Executions

The following two cross-cutting scenarios were not executed as separate consolidated test runs. However, their principal
acceptance criteria are already represented by the evidence collected across the existing functional executions.

| Scenario | Status | Existing coverage / disposition |
|---|---|---|
| RAG advisory-only behaviour | REDUNDANT — COVERED BY EXISTING EXECUTIONS | INC-10 demonstrated relevant RAG retrieval alongside deterministic incident classification and routing. INC-11 demonstrated that a NO_MATCHES result did not prevent deterministic classification, JSM creation or notification. INC-12 demonstrated continued deterministic processing when RAG was unavailable. INC-14 demonstrated that the access-request path bypassed RAG entirely. These executions establish the advisory nature of RAG within the tested paths. Independent approval/rejection validation remains limited by T15. |
| Critical-path regression | REDUNDANT — COVERED BY EXISTING EXECUTIONS | The required paths are represented by INC-01 (manual review), INC-02 (mandatory-field validation), INC-03 and INC-07 (classified incident processing), INC-04 / INC-05 (malformed-input validation), INC-13 (access-request creation) and INC-14 (access/RAG separation). The individual executions provide evidence for these paths; a separate consolidated regression run was not performed. |

These entries remain in the register for traceability and coverage mapping. They are not additional independent test executions.

No new execution identifiers, JSM tickets or evidence records are implied by this classification.

This disposition does not establish independent multi-user approval/rejection behaviour, which remains partially verified under T15.

## 4. Known Testing Limitations

The following limitations apply to the results:

1. Testing was conducted in a local WSL development environment.
2. The RAG knowledge base contains synthetic support documentation.
3. The relevance threshold was calibrated against the synthetic demonstration corpus only.
4. Independent multi-user approval and rejection were not validated.
5. The ambiguous JSM outcome test used a simulated client-side timeout.
6. SMTP delivery was tested using Mailpit rather than a production email provider.
7. SMTP continuation-on-error does not provide durable retry or recovery.
8. Production-scale load, stress and high-availability testing were not performed.
9. The Agent Integration Facade is an interface/mock prototype only. No live agent runtime, MCP integration, orchestration or production authentication is implemented.
10. Formal verification and security penetration testing were not performed.

The results apply to the specific configurations and environment used during the recorded executions.

## 5. Evidence Preservation

Supporting evidence is retained in the repository's test-results, screenshots, payload and log directories.

The evidence includes, where applicable:

- Original test payloads.
- HTTP responses.
- n8n execution traces.
- Data Table records.
- JSM issue details and field values.
- Mailpit messages.
- RAG service health and query logs.
- Failure and reconciliation outputs.
- Screenshots and limitation notes.

Failed attempts are retained when they explain a configuration correction or demonstrate a failure-handling path.

In particular:

- INC-13's initial failed attempt is retained alongside the corrected successful attempt.
- INC-08's failure evidence is retained even though the exact P4 execution identifier was not transcribed in the handover.
- INC-10 diagnostic attempts are distinguished from the successful integrated execution.
- The redundant INC-12-covered scenario does not require a duplicate ticket or duplicate notification.

Historical n8n-only evidence remains separate under `test-results/n8n_pre_JSM/`.

The selected functional validation cycle has produced:

- 14 PASS entries.
- 1 BLOCKED — PARTIALLY VERIFIED entry.
- 0 NOT TESTED entries.
- 3 REDUNDANT / COVERED BY EXISTING EXECUTIONS entries.
- 0 FAIL entries.

The two cross-cutting scenarios are covered through existing functional execution evidence and are not counted as additional
standalone test runs.

This represents completion of the selected evidence-backed coverage, not completion of every test from the original 53-check plan.

The native approval limitation remains visible in the final record.

## 6. Publication and Production Smoke Testing

The V2 workflow was imported as a separate release candidate, published and activated.
The earlier V1 workflow was unpublished to release the shared production webhook path.

A targeted production smoke test was executed against the active V2 endpoint on 2026-12-30.
This test is recorded separately from the pre-publication functional test register.

### SMOKE-01 — Valid incident submission

| Field | Observed result |
|---|---|
| Status | PASS |
| Endpoint | POST /webhook/incident-intake |
| HTTP response | 201 Created |
| Incident ID | P4-SMOKE-20261230-001 |
| Classification | Performance |
| Priority | Medium |
| Assignment team | Application Support |
| Routing result | ROUTED |
| Execution status | COMPLETED |
| JSM request type | 8 |
| JSM issue | ITSMP4-28 |
| JSM issue ID | 10031 |

The production smoke test was verified through the HTTP response, n8n execution, completed idempotency record, JSM ticket and Mailpit email receipt.

The response indicated that no classification/escalation notification was required. An email was nevertheless received and verified separately;
this distinction is retained rather than treating the response notification field as proof of email delivery.

Evidence is preserved under `test-results/production-smoke/SMOKE-01/`, including the submitted payload, HTTP response log, JSM evidence, Mailpit evidence
and verification record.

SMOKE-01 is one targeted production smoke test. It does not replace or increase the count of the selected functional test register, and it does not
establish production-scale, security, resilience or high-availability readiness.

## 7. Conclusion

The selected functional test programme demonstrated the principal incident and access-request processing paths, deterministic validation and classification,
RAG retrieval and fallback, JSM request creation, idempotency, reconciliation and SMTP notification behaviour.

The separate post-publication SMOKE-01 test verified a successful request through the active V2 webhook, including classification, routing, JSM creation,
completed idempotency state and email receipt.

The test record preserves the limitation around native multi-user approval validation and distinguishes existing functional coverage from independently executed scenarios. These results apply to the specific configurations and environment used during the recorded executions; they do not constitute a claim of
production-scale or security validation.
