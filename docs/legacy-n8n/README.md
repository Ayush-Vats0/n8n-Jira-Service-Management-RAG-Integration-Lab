# n8n — IT Incident Intake, Classification and Routing

## 1. Overview

This project demonstrates an API-driven IT incident intake, classification and routing workflow implemented using **n8n Community Edition**.

The workflow simulates an IT support automation process in which incoming incident requests are validated, classified, assigned to appropriate support teams,
and evaluated for human review and escalation.

The implementation uses a locally hosted n8n instance running inside Docker on Ubuntu WSL2.

The objective is to demonstrate practical workflow automation, API-based integration, structured data processing, conditional execution, error handling,
and incident-routing logic.

## 2. Project Objectives

The implementation aims to demonstrate:

- HTTP webhook-based incident intake.
- Input validation and data normalization.
- Rule-based incident classification.
- Incident priority determination.
- Assignment-team selection.
- Human-review and approval requirements.
- Escalation decision-making.
- Notification preparation.
- Structured HTTP responses.
- Validation-error handling.
- Local Docker-based deployment.
- Workflow export and reproducible test execution.

## 3. Incident Processing Lifecycle

The workflow is based on the following incident lifecycle:

**Intake → Validate → Classify → Route → Notify → Escalate → Resolve**

The current n8n implementation covers intake through notification preparation and escalation decisions.

Actual incident resolution and closure are outside the scope of this demonstration.

## 4. Implemented Workflow

The workflow is named:

`P4 - IT Incident Intake and Routing`

It contains nine nodes:

| Component | Responsibility |
|---|---|
| Webhook | Receives incoming incident requests through HTTP POST |
| Validate and Normalize Incident | Validates required fields and normalizes input |
| If | Separates valid and invalid requests |
| Return Validation Success | Handles the valid validation branch |
| Respond to Webhook | Returns the invalid-payload response |
| Classify Incident and Set Priority | Determines incident category and priority |
| Assign Incident Team | Determines the responsible support team |
| Determine Review and Escalation | Evaluates human-review and escalation requirements |
| Prepare Notification and Execution Log | Prepares notification information and an execution-log object |

The workflow uses Code nodes for data processing and business rules, an IF node for conditional branching, and Respond to Webhook nodes for HTTP responses.

## 5. Incident Classification and Routing

The implementation supports four classification outcomes:

| Incident Category | Priority | Assignment Team | Routing Result |
|---|---|---|---|
| Service Outage | High | Platform Operations | ROUTED |
| Performance | Medium | Application Support | ROUTED |
| Access Request | Low | Identity / Access Support | PENDING_APPROVAL |
| Unclassified | Unassigned | Service Desk - Manual Triage | MANUAL_REVIEW |

Additional decision logic:

- High-priority service outages require human review and immediate escalation.
- Access requests require human approval.
- Unclassified incidents are directed to manual triage.
- Other classified incidents follow their corresponding routing outcomes.

## 6. Deployment Environment

The n8n instance is deployed locally using:

- Windows 10
- Ubuntu WSL2
- Docker Engine
- Docker Compose
- n8n Community Edition
- Firefox browser

The Docker container is named:

`project4-n8n`

The application is accessible locally at:

`http://localhost:5678`

The deployment uses a persistent Docker volume for n8n application data and configured container resource limits.

## 7. Webhook Interface

The workflow exposes an HTTP POST endpoint:

`http://localhost:5678/webhook/incident-intake`

A valid incident request contains the following fields:

| Field | Description |
|---|---|
| incident_id | Unique incident identifier |
| description | Incident description |
| source | Origin of the incident request |
| requester | Requesting user identifier |

The workflow validates these fields before proceeding with classification and routing.

Invalid requests receive an HTTP 400 response with validation-error information.

## 8. Test Coverage

Five synthetic test cases are included.

| Test ID | Scenario | Expected HTTP Status |
|---|---|---|
| TC-01 | Production application unavailable | 200 |
| TC-02 | Application performance degradation | 200 |
| TC-03 | General user access request | 200 |
| TC-04 | Unknown incident classification | 200 |
| TC-05 | Missing requester field | 400 |

All five test cases were executed successfully against the production webhook.

The test scripts and synthetic incident dataset are maintained separately from the workflow implementation.

## 9. Repository Artifacts

The implementation artifacts are organized as follows:

| Artifact | Location |
|---|---|
| Docker Compose configuration | `demos/n8n/compose.yaml` |
| Exported n8n workflow | `demos/n8n/p4-incident-intake-routing.json` |
| Individual test scripts | `demos/n8n/test_TC_*.sh` |
| Supporting verification scripts | `demos/n8n/` |
| Synthetic incident dataset | `sample-data/synthetic_incidents.json` |
| Screenshots and execution evidence | `screenshots/n8n_pre_JSM/` and `test-results/n8n_pre_JSM/` |

## 10. Current Limitations

This implementation is a local portfolio demonstration and not a production ITSM deployment.

The following capabilities are not implemented in this version:

- External ITSM platform integration.
- Actual email or messaging notification delivery.
- Persistent storage of the generated execution-log object.
- Authentication and authorization for webhook requests.
- Automated incident resolution and closure.
- Production-scale monitoring and resilience.

The notification information and execution-log object are prepared within the workflow but are not independently delivered or persisted.

## 11. Detailed Documentation

Detailed implementation documentation will be maintained separately:

- Architecture and workflow design
- Deployment and configuration guide
- Workflow logic and decision rules
- Test strategy and validation

Test execution evidence and screenshots will also be maintained separately.

---

**Project:** Multi-Platform Agent Deployment Demos & Automation Lab
**Component:** n8n Incident Intake and Routing
**Implementation:** n8n Community Edition on Docker / Ubuntu WSL2
