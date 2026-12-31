# n8n — Architecture and Workflow Design

## 1. Purpose

This document describes the architecture of the n8n-based IT Incident Intake, Classification and Routing workflow.

It covers the local deployment topology, workflow structure, processing sequence, data flow, classification and routing decisions, and error-handling behavior.

The implementation is designed as a modular workflow in which each processing stage has a distinct responsibility.

## 2. System Architecture

The solution consists of two principal layers:

1. **Deployment Layer** — provides the local runtime environment for n8n.
2. **Workflow Layer** — implements incident intake, validation, classification, routing, and decision-making.

### 2.1 Deployment Layer

The deployment uses the following components:

| Component | Role |
|---|---|
| Windows 10 | Host operating system |
| Ubuntu WSL2 | Linux execution environment |
| Docker Engine | Container runtime |
| Docker Compose | Container deployment configuration |
| n8n Community Edition | Workflow automation engine |
| Firefox | Browser-based interface and workflow management |

The n8n application runs inside the Docker container `project4-n8n`.

The host port is bound to `127.0.0.1:5678` and mapped to port `5678` inside the container.

The browser accesses the application through:

`http://localhost:5678`

### 2.2 Deployment Topology

```text
+---------------------------------------------+
|              Windows 10 Host                |
|                                             |
|  +---------------------------------------+  |
|  |               Firefox                 |  |
|  |        http://localhost:5678          |  |
|  +-------------------+-------------------+  |
|                      |                      |
|               localhost forwarding         |
|                      |                      |
|  +-------------------v-------------------+  |
|  |             Ubuntu WSL2               |  |
|  |                                       |  |
|  |  +---------------------------------+  |  |
|  |  |          Docker Engine          |  |  |
|  |  |                                 |  |  |
|  |  |  +---------------------------+  |  |  |
|  |  |  | Container: project4-n8n   |  |  |  |
|  |  |  |                           |  |  |  |
|  |  |  |       n8n :5678           |  |  |  |
|  |  |  |                           |  |  |  |
|  |  |  +-------------+-------------+  |  |  |
|  |  |                |                |  |  |
|  |  +----------------|----------------+  |  |
|  |                   |                   |  |
|  |             n8n_data volume           |  |
|  +---------------------------------------+  |
+---------------------------------------------+
```

The named Docker volume stores n8n application data independently of the container lifecycle.

## 3. Workflow Architecture

The workflow is named:

`P4 - IT Incident Intake and Routing`

It implements an HTTP webhook-driven processing pipeline.

### 3.1 High-Level Processing Flow

```text
                  Incoming HTTP POST
                         |
                         v
                   [Webhook]
                         |
                         v
            [Validate and Normalize]
                         |
                         v
                       [IF]
                     /     \
               Invalid     Valid
                  |          |
                  v          v
             [HTTP 400]  [Continue Processing]
                             |
                             v
                 [Classify and Set Priority]
                             |
                             v
                    [Assign Incident Team]
                             |
                             v
                 [Determine Review and
                       Escalation]
                             |
                             v
                 [Prepare Notification and
                    Execution Log]
                             |
                             v
                     [HTTP 200]
```

The diagram describes the logical processing sequence. The exported workflow contains nine nodes, including the response nodes used for the
validation and processing paths.

## 4. Workflow Component Responsibilities

### 4.1 Webhook — Incident Intake

The Webhook node acts as the workflow entry point.

Configuration:

- HTTP method: POST
- Path: `incident-intake`
- Production endpoint: `/webhook/incident-intake`
- Request content type: JSON
- Authentication: None in this local demonstration
- Response handling: Respond to Webhook nodes

The webhook receives the incident payload and passes it into the validation stage.

### 4.2 Validate and Normalize Incident

This Code node validates the incoming request.

Required fields:

- `incident_id`
- `description`
- `source`
- `requester`

The node checks that the required values are non-empty strings and normalizes their values.

It produces validation information, including:

- `is_valid`
- `errors`
- Normalized incident fields

### 4.3 IF — Validation Branching

The IF node evaluates the validation result.

It separates the workflow into two logical paths:

**Invalid path**

The workflow returns an HTTP 400 response containing:

- Rejection status
- Incident identifier, where available
- Validation failure message
- Validation errors

**Valid path**

The workflow proceeds to classification and subsequent processing.

### 4.4 Classify Incident and Set Priority

This Code node applies rule-based classification to the incident description.

Supported categories:

| Category | Priority |
|---|---|
| Service Outage | High |
| Performance | Medium |
| Access Request | Low |
| Unclassified | Unassigned |

The node also sets the classification status.

Classification is performed from the incident description using defined matching rules. Expected test outcomes are not used as classification input.

### 4.5 Assign Incident Team

This Code node maps the classification outcome to a support team.

| Category | Assignment Team | Routing Result |
|---|---|---|
| Service Outage | Platform Operations | ROUTED |
| Performance | Application Support | ROUTED |
| Access Request | Identity / Access Support | PENDING_APPROVAL |
| Unclassified | Service Desk - Manual Triage | MANUAL_REVIEW |

The routing result distinguishes ordinary routing from approval-dependent and manual-review cases.

### 4.6 Determine Review and Escalation

This Code node evaluates whether an incident requires human intervention or escalation.

| Condition | Human Review | Escalation |
|---|---|---|
| High-priority service outage | Required | Immediate |
| Access Request | Required | Not required |
| Unclassified incident | Required | Not required |
| Ordinary Performance incident | Not required | Not required |

The node produces review and escalation fields, including:

- `human_review_required`
- `review_reason`
- `escalation_required`
- `escalation_level`

### 4.7 Prepare Notification and Execution Log

The final Code node prepares notification information and an execution-log object.

Supported notification types:

- `URGENT_ESCALATION`
- `APPROVAL_REQUEST`
- `MANUAL_TRIAGE`
- `NONE`

The execution-log object captures processing information such as incident identifier, validation status, classification, routing, review, escalation,
and execution status.

The current implementation prepares these data structures but does not deliver notifications to an external service or persist the execution-log object independently.

### 4.8 Respond to Webhook

The response nodes return structured HTTP responses to the caller.

- Invalid requests receive HTTP 400.
- Successfully processed requests receive HTTP 200.

The successful response exposes the incident classification, priority, assignment, routing result, review decision, escalation decision,
notification information, and execution status.

## 5. Incident Data Flow

The incident payload moves through the workflow as structured JSON data.

### 5.1 Incoming Payload

Example:

```json
{
  "incident_id": "DEMO-001",
  "description": "Production application is unavailable",
  "source": "portfolio-demo",
  "requester": "demo-user-01"
}
```

### 5.2 Processing Stages

| Stage | Main Processing Output |
|---|---|
| Intake | Received incident payload |
| Validation | Validity result and normalized fields |
| Classification | Category, priority, classification status |
| Assignment | Assignment team and routing result |
| Review and escalation | Review and escalation decisions |
| Notification preparation | Notification type and message |
| Execution-log preparation | Processing information and execution status |

### 5.3 Successful Response

For TC-01, the expected business outcome includes:

- Category: Service Outage
- Priority: High
- Assignment team: Platform Operations
- Routing result: ROUTED
- Human review: Required
- Escalation: Required
- Escalation level: IMMEDIATE

The workflow returns these processing results to the HTTP caller.

## 6. Error Handling

The current implementation explicitly handles invalid input.

### 6.1 Validation Failure

If a required field is missing or invalid:

1. The validation node records the validation error.
2. The IF node directs execution to the invalid branch.
3. The Respond to Webhook node returns HTTP 400.
4. The response identifies the validation failure.

Example:

```json
{
  "status": "rejected",
  "incident_id": "DEMO-INVALID",
  "message": "Incident payload validation failed",
  "errors": [
    "Missing or invalid field: requester"
  ]
}
```

### 6.2 Unclassified Incidents

An incident that does not match the supported classification rules is not treated as a validation failure.

Instead, it is assigned:

- Category: Unclassified
- Priority: Unassigned
- Team: Service Desk - Manual Triage
- Routing result: MANUAL_REVIEW

Human review is required.

This separates malformed input from valid but unrecognized incident descriptions.

## 7. Runtime and Resource Boundaries

The Docker Compose configuration defines:

| Resource | Configuration |
|---|---|
| Memory limit | 1536 MB |
| CPU limit | 1.5 CPUs |
| Process limit | 256 |
| Restart policy | unless-stopped |
| Host binding | 127.0.0.1:5678 |
| Persistent volume | n8n_data |

These limits constrain the local deployment and are intended for the available development environment.

## 8. Architecture Limitations

The current architecture does not include:

- External ITSM database connectivity.
- External notification delivery.
- Persistent audit-log storage.
- Webhook authentication.
- Automated incident resolution.
- Distributed execution or high availability.
- LLM-based classification.

The implementation is a local workflow-automation demonstration. These capabilities may be considered in later integration stages.

## 9. Related Artifacts

| Artifact | Location |
|---|---|
| Workflow export | `demos/n8n/p4-incident-intake-routing.json` |
| Docker Compose configuration | `demos/n8n/compose.yaml` |
| Synthetic test data | `sample-data/synthetic_incidents.json` |
| Test scripts | `demos/n8n/test_TC_*.sh` |
| n8n README | `docs/n8n/README.md` |
