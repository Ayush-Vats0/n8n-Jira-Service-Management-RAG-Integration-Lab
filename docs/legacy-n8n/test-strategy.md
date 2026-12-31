# n8n Test Strategy

## 1. Purpose

This document defines the testing approach for the n8n-based IT Incident Intake and Routing demonstration.

The objective is to verify that the workflow correctly:

- Accepts incident payloads through its production webhook.
- Validates and normalizes incoming data.
- Rejects invalid payloads.
- Classifies incidents using predefined rules.
- Determines incident priority.
- Assigns the appropriate support team.
- Identifies human-review and escalation requirements.
- Prepares notification information.
- Returns structured HTTP responses.

This document describes the test design and expected behavior. Actual execution evidence is maintained separately.

## 2. Testing Scope

### 2.1 Included

| Area | Testing objective |
|---|---|
| Webhook intake | Verify HTTP POST payload reception |
| Input validation | Verify required-field validation |
| Normalization | Verify input normalization |
| Classification | Verify category and priority decisions |
| Routing | Verify support-team selection |
| Human review | Verify review requirements |
| Escalation | Verify escalation decisions |
| Notification preparation | Verify notification type and content |
| HTTP response | Verify response status and structure |
| Runtime health | Verify n8n availability and restart behavior |

### 2.2 Excluded

The following are outside the scope of the current demonstration:

- External ITSM record creation.
- Actual notification delivery.
- Persistent audit-log verification.
- Load and stress testing.
- Security penetration testing.
- High-availability and disaster-recovery testing.
- Production authentication and authorization testing.

## 3. Test Environment

| Component | Configuration |
|---|---|
| Host OS | Windows 10 |
| Linux environment | Ubuntu 26.04.1 LTS on WSL2 |
| Container runtime | Docker Engine |
| Automation platform | n8n Community Edition |
| n8n version | 3.7.5 (observed during implementation) |
| Container | `project4-n8n` |
| Webhook method | HTTP POST |
| Webhook path | `/webhook/incident-intake` |
| Access URL | `http://localhost:5678` |
| Test interface | Bash and curl |

The workflow is published and active for production-webhook testing.

## 4. Test Data

The test suite uses synthetic incident payloads stored in:

`sample-data/synthetic_incidents.json`

Five test cases cover the current classification and validation paths.

## 5. Functional Test Cases

### TC-01: Service Outage Classification

**Test objective:** Verify that a service outage is classified as High priority and routed to Platform Operations.

**Input description:**

`Production application is unavailable`

**Expected results:**

| Field | Expected value |
|---|---|
| HTTP status | 200 |
| Category | Service Outage |
| Priority | High |
| Assignment team | Platform Operations |
| Routing result | ROUTED |
| Human review | Required |
| Escalation | Required |
| Escalation level | IMMEDIATE |
| Notification type | URGENT_ESCALATION |
| Execution status | PROCESSED |

**Acceptance criterion:** The workflow must return the expected classification, routing, review, and escalation information.

### TC-02: Performance Degradation Classification

**Test objective:** Verify that a performance-related incident is classified and routed correctly.

**Input description:**

`Application performance degradation`

**Expected results:**

| Field | Expected value |
|---|---|
| HTTP status | 200 |
| Category | Performance |
| Priority | Medium |
| Assignment team | Application Support |
| Routing result | ROUTED |
| Human review | Not required |
| Escalation | Not required |
| Notification type | NONE |
| Execution status | PROCESSED |

**Acceptance criterion:** The workflow must classify the incident as Performance and route it to Application Support without unnecessary review or escalation.

### TC-03: Access Request Classification

**Test objective:** Verify that an access request is routed through an approval-dependent path.

**Input description:**

`General user access request`

**Expected results:**

| Field | Expected value |
|---|---|
| HTTP status | 200 |
| Category | Access Request |
| Priority | Low |
| Assignment team | Identity / Access Support |
| Routing result | PENDING_APPROVAL |
| Human review | Required |
| Escalation | Not required |
| Notification type | APPROVAL_REQUEST |
| Execution status | PROCESSED |

**Acceptance criterion:** The workflow must identify the access request and indicate that approval is required.

### TC-04: Unknown Classification

**Test objective:** Verify that an incident without a matching classification pattern is sent for manual triage.

**Input description:**

`The application displays an unexpected message`

**Expected results:**

| Field | Expected value |
|---|---|
| HTTP status | 200 |
| Category | Unclassified |
| Priority | Unassigned |
| Assignment team | Service Desk - Manual Triage |
| Routing result | MANUAL_REVIEW |
| Human review | Required |
| Escalation | Not required |
| Notification type | MANUAL_TRIAGE |
| Execution status | PROCESSED |

**Acceptance criterion:** The workflow must not force an unknown incident into an unrelated classification. It must identify the incident for manual triage.

### TC-05: Invalid Payload

**Test objective:** Verify that the workflow rejects a payload missing a required field.

**Test condition:** The `requester` field is omitted.

**Expected results:**

| Field | Expected value |
|---|---|
| HTTP status | 400 |
| Status | rejected |
| Incident ID | DEMO-INVALID |
| Validation error | Missing or invalid field: requester |

**Acceptance criterion:** The workflow must reject the payload and return a structured validation error instead of continuing to classification.

## 6. Runtime Verification

Runtime checks verify that the automation platform remains available independently of individual workflow test cases.

### 6.1 Health Check

Endpoint:

`http://localhost:5678/healthz`

Expected result:

- HTTP 200
- JSON response indicating healthy status.

### 6.2 Container Verification

Verify that:

- The `project4-n8n` container is running.
- The expected port mapping is present.
- The persistent volume is attached.
- Resource consumption remains within the configured limits.

### 6.3 Restart Verification

After restarting the n8n container, verify:

1. The container starts successfully.
2. The health endpoint responds successfully.
3. The workflow remains available and active.
4. The production webhook responds.
5. The functional test cases still pass.

## 7. Test Execution Method

The test cases are executed using the individual Bash scripts under:

`demos/n8n/`

The scripts submit HTTP POST requests to the production webhook:

`http://localhost:5678/webhook/incident-intake`

The HTTP response is inspected for:

- Status code.
- Classification.
- Priority.
- Routing result.
- Review and escalation flags.
- Notification preparation.
- Execution status.

The test scripts are executed individually so that each test result can be identified and reviewed.

## 8. Test Acceptance Criteria

The n8n demonstration is considered functionally verified when:

1. The production webhook accepts valid incident payloads.
2. All four valid test cases return HTTP 200.
3. The invalid payload test returns HTTP 400.
4. Each valid test case produces its expected classification.
5. Each valid test case produces its expected routing result.
6. Human-review and escalation decisions match the defined rules.
7. Notification preparation matches the expected scenario.
8. The n8n health endpoint responds successfully.
9. The workflow remains available after a container restart.

Acceptance is limited to the scenarios tested. It does not establish production readiness, security assurance, or performance under load.

## 9. Test Evidence

Actual test outputs and screenshots will be maintained separately.

Planned evidence locations:

| Evidence | Location |
|---|---|
| Test execution logs | `test-results/n8n_pre_JSM/` |
| Screenshots | `screenshots/n8n_pre_JSM/` |
| Synthetic test inputs | `sample-data/synthetic_incidents.json` |
| Test scripts | `demos/n8n/` |

No test-result files or screenshot evidence are asserted by this document. They will be added after collection and verification.

## 10. Known Testing Limitations

The current test suite is a small functional test set.

It does not establish:

- Complete coverage of all possible incident descriptions.
- Classification accuracy beyond the defined test cases.
- Concurrent request handling capacity.
- Maximum throughput or response latency.
- Behavior under prolonged network or container failures.
- Security against unauthorized webhook requests.
- Persistent audit-log correctness.
- Successful integration with external ITSM or notification systems.

These areas require additional test cases and infrastructure when the project moves beyond the local demonstration.

## 11. Related Documentation

- `docs/n8n/README.md`
- `docs/n8n/architecture.md`
- `docs/n8n/deployment-guide.md`
- `docs/n8n/workflow-logic.md`
