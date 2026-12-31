# n8n Test Execution and Evidence Report

## 1. Document Information

| Field | Value |
|---|---|
| Project | Multi-Platform Agent Deployment & Automation Lab |
| Platform | n8n Community Edition |
| Workflow | P4 - IT Incident Intake and Routing |
| Workflow Version | v1.0.0 - Incident Intake, Classification and Routing |
| Test Environment | Ubuntu 26.04.1 LTS on WSL2 |
| Deployment | Docker Engine |
| n8n Version | 3.7.5 |
| Test Date | 24 December 2026 |
| Overall Result | PASS |

## 2. Testing Objectives

The objective of this test cycle was to verify:

- Incident payload validation and normalization.
- Automatic incident classification.
- Priority assignment.
- Incident team routing.
- Human review requirements.
- Escalation decisions.
- Notification preparation.
- Invalid payload rejection.
- Production webhook availability.
- Container runtime configuration.
- Application health and restart recovery.
- Workflow persistence and functionality after restart.

## 3. Functional Test Results

Five synthetic incident scenarios were executed against the production webhook.

| Test ID | Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC-01 | Service Outage | High priority, Platform Operations, immediate escalation | Matched expected result | PASS |
| TC-02 | Performance Degradation | Medium priority, Application Support, no escalation | Matched expected result | PASS |
| TC-03 | Access Request | Low priority, Identity / Access Support, approval required | Matched expected result | PASS |
| TC-04 | Unknown Classification | Unclassified, manual triage, human review | Matched expected result | PASS |
| TC-05 | Invalid Payload | HTTP 400, request rejected, validation error returned | Matched expected result | PASS |

### 3.1 TC-01 — Service Outage

- Incident ID: DEMO-001
- Classification: Service Outage
- Priority: High
- Assignment Team: Platform Operations
- Routing Result: ROUTED
- Human Review: Required
- Escalation: Required
- Escalation Level: IMMEDIATE
- Notification Type: URGENT_ESCALATION
- HTTP Response: 200 OK
- Execution Status: PROCESSED

Evidence: `TC-01-service-outage.log`

### 3.2 TC-02 — Performance Degradation

- Incident ID: DEMO-002
- Classification: Performance
- Priority: Medium
- Assignment Team: Application Support
- Routing Result: ROUTED
- Human Review: Not Required
- Escalation: Not Required
- Notification: NONE
- HTTP Response: 200 OK
- Execution Status: PROCESSED

Evidence: `TC-02-performance-degradation.log`

### 3.3 TC-03 — Access Request

- Incident ID: DEMO-003
- Classification: Access Request
- Priority: Low
- Assignment Team: Identity / Access Support
- Routing Result: PENDING_APPROVAL
- Human Review: Required
- Escalation: Not Required
- Notification Type: APPROVAL_REQUEST
- HTTP Response: 200 OK
- Execution Status: PROCESSED

Evidence: `TC-03-access-request.log`

### 3.4 TC-04 — Unknown Classification

- Incident ID: DEMO-004
- Classification: Unclassified
- Priority: Unassigned
- Assignment Team: Service Desk - Manual Triage
- Routing Result: MANUAL_REVIEW
- Human Review: Required
- Escalation: Not Required
- Notification Type: MANUAL_TRIAGE
- HTTP Response: 200 OK
- Execution Status: PROCESSED

Evidence: `TC-04-unknown-classification.log`

### 3.5 TC-05 — Invalid Payload

- Incident ID: DEMO-INVALID
- Missing Field: requester
- Validation Result: FAILED
- Expected Behaviour: Reject the request.
- HTTP Response: 400 Bad Request
- Response Status: rejected
- Validation Error: Missing or invalid field: requester

Evidence: `TC-05-invalid-payload.log`

## 4. Runtime Verification

### 4.1 Application Health

The n8n health endpoint was tested:

`http://localhost:5678/healthz`

Observed result:

- HTTP Response: 200 OK
- Response Body: `{"status":"ok"}`

Evidence: `runtime-health.log`

### 4.2 Docker Container Verification

The running container was inspected.

| Property | Observed Configuration |
|---|---|
| Container Name | project4-n8n |
| Image | docker.n8n.io/n8nio/n8n:latest |
| Container Status | Running |
| Restart Policy | unless-stopped |
| Memory Limit | 1.5 GiB |
| CPU Limit | 1.5 CPUs |
| PID Limit | 256 |
| Published Port | 127.0.0.1:5678 |
| Persistent Volume | n8n_n8n_data |
| Container Data Path | /home/node/.n8n |

Evidence: `docker-runtime-verification.log`

### 4.3 Restart and Recovery Verification

The n8n container was restarted using Docker.

Observed sequence:

1. Docker successfully restarted the container.
2. The container entered the running state.
3. Initial health requests encountered temporary connection resets while the application was starting.
4. Subsequent health checks returned `{"status":"ok"}`.
5. The final HTTP health request returned 200 OK.

Result: PASS

Evidence: `restart-verification.log`

### 4.4 Post-Restart Functional Verification

After the container restart, TC-01 was executed again through the production webhook.

Observed result:

- HTTP Response: 200 OK
- Incident ID: DEMO-001
- Classification: Service Outage
- Priority: High
- Assignment Team: Platform Operations
- Escalation Level: IMMEDIATE
- Execution Status: PROCESSED

Result: PASS

Evidence: `post-restart-TC-01.log`

## 5. Screenshot Evidence

Screenshots are stored in `screenshots/n8n_pre_JSM/`.

| Screenshot | Description |
|---|---|
| workflow-overview.webp | Complete workflow and published status |
| TC-01-service-outage-execution.webp | Service outage execution graph |
| TC-01-service-outage-log.webp | Service outage node input/output |
| TC-02-performance-execution.webp | Performance execution graph |
| TC-02-performance-execution-log.webp | Performance node input/output |
| TC-03-access-request-execution.webp | Access request execution graph |
| TC-03-access-request-log.webp | Access request node input/output |
| TC-04-manual-triage-execution.webp | Manual triage execution graph |
| TC-04-manual-triage-log.webp | Manual triage node input/output |
| TC-05-invalid-payload-execution.webp | Invalid payload execution graph |
| TC-05-invalid-payload-log.webp | Invalid payload response and validation details |

## 6. Overall Test Summary

| Category | Result |
|---|---|
| Functional Tests | 5/5 Passed |
| Application Health | PASS |
| Docker Runtime Verification | PASS |
| Container Restart Verification | PASS |
| Post-Restart Functional Test | PASS |
| Screenshot Evidence | Collected |

**Overall Result: PASS**

The n8n incident intake and routing workflow successfully completed all five functional test scenarios.

Runtime health, Docker configuration, restart recovery and post-restart workflow functionality were also verified.

## 7. Known Limitations

The following capabilities are outside the current implementation scope:

- No live ServiceNow or other ITSM integration.
- No external email or messaging delivery.
- No persistent audit-log storage.
- Classification is rule-based rather than LLM-based.
- Human review and approval are represented as workflow decisions; no actual human approval interface is implemented.

The workflow prepares notification content and execution-log data but does not independently deliver notifications or persist audit records.

## 8. Conclusion

The n8n implementation has passed its defined functional and runtime verification tests.

The workflow is published, accessible through its production webhook and operational after container restart.

The collected logs and screenshots provide supporting evidence for the tested behaviour and deployment configuration.

This concludes the n8n testing and evidence-collection phase of Project 4.
