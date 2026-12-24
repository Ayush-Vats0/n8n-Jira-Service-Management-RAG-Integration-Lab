# Multi-Platform Agent Deployment & Automation Lab

## Overview

This project demonstrates the design, deployment and testing of an IT support incident-intake, classification and routing workflow across multiple automation and ITSM platforms.

The shared scenario follows this lifecycle:

**Intake → Validate → Classify → Route → Notify → Escalate → Resolve**

The project uses a common set of synthetic incident scenarios so that platform implementations can be examined against consistent expected outcomes.

## Platform implementation status

| Platform | Purpose | Status |
|---|---|---|
| n8n | API-based incident intake and workflow automation | Implemented and tested |
| Microsoft Power Automate | Enterprise workflow automation | Planned |
| BMC Helix ITSM | ITSM incident lifecycle implementation | Planned |
| ServiceNow | ITSM incident lifecycle implementation | Deferred until PDI availability |

ServiceNow implementation is deferred pending availability of a Personal Developer Instance.

## Current implementation: n8n

The n8n workflow accepts incident data through an HTTP POST webhook, validates and normalizes the payload, classifies the incident, determines priority, assigns a team, evaluates human-review and escalation requirements, and prepares a notification and execution-log object.

The implementation includes:
- Required-field validation and HTTP 400 rejection.
- Rule-based incident classification.
- Priority assignment and team routing.
- Human-review and escalation decisions.
- Notification preparation.
- In-memory execution-log generation.
- Five synthetic test scenarios.

Notifications are prepared as workflow output; this version does not deliver external notifications. Execution-log data is generated in memory and is not persisted to a separate logging system.

## Repository structure

```text
.
├── README.md
├── demos/
│   └── n8n/
│       ├── compose.yaml
│       ├── p4-incident-intake-routing.json
│       ├── test_TC_*.sh
│       └── supporting verification scripts
├── docs/
│   ├── architecture.md
│   ├── deployment-notes.md
│   ├── platform-comparison.md
│   └── test-strategy.md
├── sample-data/
│   └── synthetic_incidents.json
├── screenshots/
├── test-results/
│   └── test-results.md
└── supporting system-inspection scripts
```

Getting started
The n8n deployment instructions are in docs/deployment-notes.md.

The workflow export is in demos/n8n/p4-incident-intake-routing.json.

The synthetic test data is in sample-data/synthetic_incidents.json.
Documentation
- Architecture
- Deployment notes
- Test strategy
- Test results
- Platform comparison — to be completed as platform implementations are validated.
Scope and limitations

This is a portfolio engineering lab, not a production ITSM deployment. The current n8n implementation uses rule-based classification and local HTTP access. It does not yet integrate with an external ITSM database, identity provider, notification service, or persistent audit-log platform.

Future platform implementations will extend the shared incident scenario while retaining clear separation between demonstrated functionality and planned capabilities.
EOF

cat > docs/architecture.md  container:5678
|
v
n8n Webhook
|
v
Validate and Normalize Incident
|
v
IF
/ 
Invalid  Valid
|       |
HTTP 400  HTTP 200 response path
|
v
Classify Incident
|
v
Assign Incident Team
|
v
Determine Review and Escalation
|
v
Prepare Notification and Execution Log
|
v
Structured HTTP response


The diagram represents the logical processing path. The successful path returns the processed incident information; the invalid path returns a validation error.

## 4. Workflow components

The exported workflow contains nine nodes:

| Node | Responsibility |
|---|---|
| Webhook | Accepts HTTP POST requests |
| Validate and Normalize Incident | Checks required fields and normalizes input |
| If | Separates valid and invalid payloads |
| Return Validation Success | Responds to valid payloads at the validation stage |
| Respond to Webhook | Returns the invalid-payload response |
| Classify Incident and Set Priority | Determines category, priority and classification status |
| Assign Incident Team | Selects the responsible team and routing result |
| Determine Review and Escalation | Determines human-review and escalation requirements |
| Prepare Notification and Execution Log | Prepares notification data and an execution-log object |

The exported workflow has seven connection groups and is marked active.

## 5. Input contract

A valid request contains four required string fields:

| Field | Description |
|---|---|
| incident_id | Incident identifier |
| description | Text describing the incident |
| source | Origin of the request |
| requester | Requesting user identifier |

The workflow validates the required fields and normalizes their values before classification.

The invalid test deliberately omits `requester`. The expected result is HTTP 400 with a validation error.

## 6. Classification and routing rules

The current rule-based implementation supports these outcomes:

| Incident category | Priority | Assignment team | Routing result |
|---|---|---|---|
| Service Outage | High | Platform Operations | ROUTED |
| Performance | Medium | Application Support | ROUTED |
| Access Request | Low | Identity / Access Support | PENDING_APPROVAL |
| Unclassified | Unassigned | Service Desk - Manual Triage | MANUAL_REVIEW |

A high-priority service outage requires human review and immediate escalation.

An access request requires human approval but is not automatically escalated.

An unclassified incident is sent for manual triage.

## 7. Notification and execution-log preparation

The final Code node prepares notification information based on the review and escalation decisions. The current notification types include:

- `URGENT_ESCALATION`
- `APPROVAL_REQUEST`
- `MANUAL_TRIAGE`
- `NONE`

The workflow also creates an execution-log object containing processing information.

These are prepared data structures. This implementation does not send an external notification or persist the execution-log object to a separate storage system.

## 8. Design boundaries

- Classification is rule-based, not an LLM inference.
- Incoming test expectations are not used as operational classification input.
- The workflow uses synthetic incident data.
- The local webhook has no authentication configured.
- Incident resolution and closure are outside the current n8n implementation.
- Cross-platform integration is not part of this implementation stage.
