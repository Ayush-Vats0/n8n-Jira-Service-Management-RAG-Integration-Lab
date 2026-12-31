# n8n Workflow Logic

## 1. Purpose

This document describes the workflow logic implemented in the n8n incident intake and routing demonstration.

The workflow accepts incident payloads through a webhook, validates the input, classifies the incident, determines the responsible support team,
evaluates review and escalation requirements, and prepares a structured response.

The implementation demonstrates automated incident processing. It does not create or update records in an external ITSM platform.

## 2. Workflow Overview

**Workflow name:** `P4 - IT Incident Intake and Routing`

**Version:** `v1.0.0 - Incident Intake, Classification and Routing`

The workflow contains nine nodes:

| No. | Node | Responsibility |
|---|---|---|
| 1 | Webhook | Receives the incident payload |
| 2 | Validate and Normalize Incident | Validates required fields and normalizes input |
| 3 | If | Checks whether validation succeeded |
| 4 | Return Validation Success | Returns the validation-success response |
| 5 | Respond to Webhook | Returns an HTTP 400 validation error |
| 6 | Classify Incident and Set Priority | Determines incident category and priority |
| 7 | Assign Incident Team | Determines the responsible support team |
| 8 | Determine Review and Escalation | Evaluates human-review and escalation requirements |
| 9 | Prepare Notification and Execution Log | Prepares notification information and an execution-log object |

## 3. Input Processing

### 3.1 Webhook

The workflow begins with an HTTP POST request to:

**Production endpoint**

`http://localhost:5678/webhook/incident-intake`

The webhook accepts JSON incident data.

### 3.2 Input Contract

The following fields are required:

| Field | Description |
|---|---|
| `incident_id` | Unique identifier for the incident |
| `description` | Description of the reported issue |
| `source` | Origin of the incident |
| `requester` | Person or entity submitting the incident |

All four fields must contain non-empty strings.

### 3.3 Validation and Normalization

The `Validate and Normalize Incident` Code node:

1. Reads the request body, falling back to the incoming JSON object when necessary.
2. Checks whether all required fields exist.
3. Checks that each required field is a non-empty string.
4. Trims leading and trailing whitespace.
5. Normalizes missing or invalid field values to empty strings.
6. Produces a validation result and a list of validation errors.

The validation result contains:

- `is_valid`
- `errors`

### 3.4 Validation Branch

The `Check Payload Validity` IF node evaluates:

`{{ $json.validation.is_valid }}`

The workflow follows one of two paths:

- **Valid:** Continues to incident classification.
- **Invalid:** Returns an HTTP 400 response.

The invalid response contains:

- `status`: `rejected`
- `incident_id`
- `message`
- `errors`

Example validation error:

`Missing or invalid field: requester`

## 4. Incident Classification

The `Classify Incident and Set Priority` Code node evaluates the incident description using predefined keyword patterns.

The current classification rules are:

| Classification | Example matching terms | Priority |
|---|---|---|
| Service Outage | unavailable, outage, service down, application down, system down, not responding | High |
| Performance | slow, performance degradation, high latency, latency, slow response, response time | Medium |
| Access Request | access request, request access, user access, permission request, access permission | Low |
| Unclassified | No matching classification pattern | Unassigned |

The classification result determines the subsequent routing and review decisions.

**Important:** This is rule-based classification using predefined patterns. It is not an LLM-based classification system.

## 5. Incident Routing

The `Assign Incident Team` Code node uses the classification result to determine the destination support team.

| Classification | Assigned team | Routing result |
|---|---|---|
| Service Outage | Platform Operations | ROUTED |
| Performance | Application Support | ROUTED |
| Access Request | Identity / Access Support | PENDING_APPROVAL |
| Unclassified | Service Desk - Manual Triage | MANUAL_REVIEW |

The routing result describes the workflow's decision. It does not represent an actual assignment inside an external ITSM platform.

## 6. Human Review and Escalation

The `Determine Review and Escalation` Code node evaluates whether an incident requires human intervention or escalation.

### 6.1 High-Priority Service Outage

Conditions:
- Classification: Service Outage
- Priority: High

Expected outcome:
- Human review required: `true`
- Escalation required: `true`
- Escalation level: `IMMEDIATE`

### 6.2 Access Request

Condition:
- Classification: Access Request

Expected outcome:
- Human review required: `true`
- Review reason: Approval required
- Escalation required: `false`

### 6.3 Unclassified Incident

Condition:
- Classification status: MANUAL_REVIEW

Expected outcome:
- Human review required: `true`
- Review reason: Manual triage required
- Escalation required: `false`

### 6.4 Other Classified Incidents

For the remaining classified incidents:

- Human review required: `false`
- Escalation required: `false`

## 7. Notification Preparation

The `Prepare Notification and Execution Log` Code node determines whether a notification should be prepared.

The notification requirement is based on:

- `escalation_required`
- `human_review_required`

A notification is prepared when either condition is true.

The current notification types are:

| Condition | Notification type |
|---|---|
| Immediate escalation | URGENT_ESCALATION |
| Access request requiring approval | APPROVAL_REQUEST |
| Unclassified incident requiring manual triage | MANUAL_TRIAGE |
| No review or escalation required | NONE |

The node prepares the notification message using the incident identifier and relevant routing information.

**Implementation boundary:** The workflow prepares notification content only. It does not send email, SMS, Teams messages, or external notifications.

## 8. Execution Log Preparation

The final Code node also prepares an in-memory `execution_log` object.

The object records information such as:

- Incident identifier
- Validation status
- Classification
- Routing decision
- Human-review requirement
- Escalation requirement
- Execution status

The current execution status for successfully processed incidents is:

`PROCESSED`

The object is part of the workflow output. It is not currently written to a persistent database or external audit-log system.

## 9. Successful Response

Successfully processed incidents receive an HTTP 200 response.

The response includes:

| Field | Description |
|---|---|
| `status` | Processing outcome |
| `incident_id` | Incident identifier |
| `category` | Classification category |
| `priority` | Assigned priority |
| `classification_status` | Classification result |
| `assignment_team` | Selected support team |
| `routing_result` | Routing decision |
| `human_review_required` | Whether human intervention is required |
| `review_reason` | Reason for human review |
| `escalation_required` | Whether escalation is required |
| `escalation_level` | Escalation level |
| `notification` | Notification preparation details |
| `execution_status` | Workflow processing status |

The notification object contains:

- `required`
- `type`
- `message`

## 10. Error Handling

The current implementation handles invalid input through the validation branch.

| Scenario | Expected behavior |
|---|---|
| Required field missing | HTTP 400 response |
| Required field is not a non-empty string | HTTP 400 response |
| Valid but unmatched description | Unclassified; manual triage |
| Valid service outage description | High-priority classification and escalation |
| Valid access request | Approval-dependent routing |

The workflow does not currently implement a complete retry mechanism, dead-letter queue, or persistent failure-management system.

## 11. Processing Sequence

```mermaid
flowchart TD
    A[Incident Webhook] --> B[Validate and Normalize]
    B --> C{Payload Valid?}
    C -->|No| D[HTTP 400 Response]
    C -->|Yes| E[Classify Incident]
    E --> F[Assign Support Team]
    F --> G[Determine Review and Escalation]
    G --> H[Prepare Notification and Execution Log]
    H --> I[HTTP 200 Response]
```

## 12. Current Implementation Boundaries

The demonstration currently provides:

- Webhook-based incident intake
- Input validation and normalization
- Rule-based incident classification
- Priority determination
- Support-team routing decisions
- Human-review and escalation evaluation
- Notification preparation
- In-memory execution-log preparation
- Structured HTTP responses

The demonstration does not currently provide:

- Persistent incident storage
- External ITSM record creation or assignment
- Actual notification delivery
- LLM-based classification
- Persistent audit logging
- Production-grade retry and dead-letter handling
- Authentication on the demonstration webhook

These capabilities may be addressed through subsequent platform integrations and extensions.

## 13. Related Artifacts

| Artifact | Location |
|---|---|
| Workflow export | `demos/n8n/p4-incident-intake-routing.json` |
| Docker Compose configuration | `demos/n8n/compose.yaml` |
| Synthetic test data | `sample-data/synthetic_incidents.json` |
| Individual test scripts | `demos/n8n/` |
| Test evidence | `test-results/n8n_pre_JSM/` |
| Screenshots | `screenshots/n8n_pre_JSM/` |

Test evidence and screenshots will be added after the evidence-collection stage.
