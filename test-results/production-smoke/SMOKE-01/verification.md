# Production Smoke Test — SMOKE-01

Date: 2026-12-30
Workflow: P4 - IT Incident Intake and Routing V2 - Release Candidate
Endpoint: POST /webhook/incident-intake

## Request
Incident ID: P4-SMOKE-20261230-001
Source: WEB_PORTAL
Requester: automation@example.test

## Observed result
HTTP status: 201 Created
Execution status: COMPLETED
Classification: Performance
Priority: Medium
Assignment team: Application Support
Routing result: ROUTED
Human review required: No
JSM request type: 8
JSM issue key: ITSMP4-28
JSM issue ID: 10031

## Verification
- [x] Production webhook returned HTTP 201.
- [x] n8n execution verified.
- [x] Idempotency record verified as COMPLETED.
- [x] JSM ticket created and verified.
- [x] Email delivery verified.

## Evidence
- SMOKE-01-valid-incident.json — submitted request.
- SMOKE-01-production-response.log — HTTP response.
- n8n execution, JSM ticket and email — verified in their respective interfaces.

## Disposition
PASS — targeted production smoke test completed successfully.

This test is separate from the pre-publication functional test suite.
