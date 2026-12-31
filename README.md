# n8n+JSM+RAG Integration Project

## Project overview

This project demonstrates an integrated IT support incident-intake, classification, routing and automation workflow using n8n, Jira Service Management (JSM),
a Retrieval-Augmented Generation (RAG) service, and SMTP email capture.

The implementation explores deterministic workflow automation, external ITSM integration, advisory knowledge retrieval, idempotent request processing,
failure handling, reconciliation and notification behaviour.

The project is a portfolio engineering lab and local development implementation. It is not a production-ready enterprise ITSM deployment.

## Implemented architecture

The principal processing flow is:

**Webhook Intake → Validation → Classification → Routing → RAG Advisory (incidents) → JSM Request → Execution State Management → Notification**

The access-request path bypasses RAG and uses the JSM access-request lifecycle.

| Component | Responsibility | Implementation status |
|---|---|---|
| n8n | Webhook intake, validation, deterministic classification, routing, orchestration, idempotency and failure handling | Implemented and tested |
| Jira Service Management | ITSM request creation, request records and configured approval lifecycle | Integrated and tested; independent multi-user
  approval/rejection remains partially verified |
| RAG service | Advisory retrieval using FastAPI, LangGraph, LangChain and Chroma | Implemented and tested |
| Mailpit | Local SMTP message capture for workflow notifications | Integrated and tested |
| Agent Integration Facade | Interface/mock prototype defining an integration boundary | Prototype only |
| Microsoft Power Platform | Selected for the wider platform comparison | Not integrated |
| Workato, UiPath and Camunda | Considered during platform selection | Not included in the final implementation |

n8n remains the workflow control and orchestration layer. JSM is the external ITSM system of record.

## Key capabilities

- HTTP webhook-based incident intake and payload validation.
- Deterministic incident classification, priority assignment and team routing.
- Human-review and escalation decisions.
- Separate incident and access-request processing paths.
- RAG retrieval as an advisory capability for incident processing.
- RAG no-match and service-unavailability fallback handling.
- JSM incident and access-request creation.
- Idempotency state tracking and duplicate-request handling.
- JSM failure normalization and ambiguous-outcome reconciliation.
- SMTP notification integration with Mailpit.
- Execution evidence, test payloads and documented limitations.

## RAG design boundary

The RAG service retrieves relevant information from a synthetic support knowledge base. Its output is advisory.

It does not determine incident priority, assign teams, approve access, create or update JSM requests, execute remediation or control the n8n workflow.

The configured retrieval threshold was calibrated against the project's synthetic demonstration corpus. It is not a universal relevance threshold or a
probability of correctness.

## Repository guide

| Path | Contents |
|---|---|
| `demos/n8n/` | n8n workflow exports, Docker Compose configuration and supporting scripts |
| `rag-service/` | FastAPI RAG service, application code, dependencies and indexing utilities |
| `docs/` | Architecture, deployment notes, platform comparison, test strategy and integration documentation |
| `docs/legacy-n8n/` | Documentation for the earlier n8n-only implementation |
| `sample-data/` | Synthetic incident and demonstration data |
| `test-payloads/` | Functional and production smoke-test request payloads |
| `test-results/` | Functional test register, execution evidence and production smoke-test records |
| `screenshots/` | Readiness, workflow and functional test evidence |

### Workflow exports

The repository includes the following workflow exports:

- `demos/n8n/p4-incident-intake-routing-v2-release-candidate-final.json` — authoritative export of the published and active V2 workflow.
- `demos/n8n/p4-incident-intake-routing.json` — historical V1 workflow, retained for implementation history.

The V2 export represents the final integrated implementation. Historical V1 documentation and supporting evidence are retained separately.

## Environment and deployment

The implementation was developed and tested in Ubuntu under WSL, with n8n and Mailpit running through Docker Compose and the RAG API running in a
Python virtual environment.

Start with:

- `docs/deployment-notes.md` — local environment and deployment instructions.
- `docs/architecture.md` — integrated system architecture and component responsibilities.
- `docs/n8n/jsm-integration-design.md` — JSM request integration and field mapping.
- `docs/test-strategy.md` — test scope and execution approach.
- `docs/platform-comparison.md` — platform selection and implementation status.
- `rag-service/README.md` — RAG service setup and API usage.

The deployment instructions describe the tested local environment, not a hardened production deployment.

## Testing and evidence

The selected functional validation cycle is recorded in `test-results/test-results.md` and `test-results/test-register.xlsx`.

The consolidated functional register contains:

- 14 PASS entries.
- 1 BLOCKED — PARTIALLY VERIFIED entry.
- 3 REDUNDANT / COVERED BY EXISTING EXECUTIONS entries.
- 0 FAIL entries.
- 0 NOT TESTED entries.

The functional test register is distinct from post-publication production smoke testing.

The V2 workflow was published and activated. Production smoke test SMOKE-01 was executed successfully against the active webhook on 2026-12-30.
Its request, HTTP response, JSM evidence, Mailpit evidence and verification record are preserved under:

`test-results/production-smoke/SMOKE-01/`

The smoke test verifies one representative incident submission. It does not establish production-scale performance, security, high availability or resilience.

## Known limitations

- The environment is a local WSL development setup.
- The RAG knowledge base is synthetic and limited in scope.
- The RAG relevance threshold is calibrated only against the demonstration corpus.
- Independent multi-user JSM approval and rejection were not validated.
- The ambiguous JSM outcome scenario used a simulated client-side timeout.
- Mailpit captures test email; a production email provider was not validated.
- SMTP continuation-on-error does not provide durable retry or recovery.
- Production-scale load, stress, high-availability and disaster-recovery testing were not performed.
- The Agent Integration Facade is an interface/mock prototype; no live agent runtime, MCP integration, autonomous orchestration or production
  authentication is implemented.
- Formal verification and security penetration testing were not performed.
- The native webhook currently has no authentication configured.

These boundaries are intentional parts of the project's evidence-based scope. Implemented, tested, partially verified and prototype
capabilities are distinguished rather than presented as equivalent.

## Author and Collaboration

- **Author:** Ayush Vats
- **GitHub:** [Ayush-Vats0](https://github.com/Ayush-Vats0)
- **Contact:** 90127732+Ayush-Vats0@users.noreply.github.com

**AI assistance:** ChatGPT (GPT-6)

**Development period:** December 2026

**Collaboration model:** Human-directed, AI-assisted engineering involving requirements analysis, workflow architecture, system integration, data modelling,
technical discussions, implementation support, debugging, testing strategy, documentation, and code review.

The project was developed through an incremental engineering and learning approach rather than a single large code-generation request.
Requirements, architectural boundaries, component responsibilities, data contracts, validation rules, failure-handling mechanisms, and integration
approaches were discussed and examined before implementation.

Development progressed through bounded engineering blocks covering workflow design, deterministic incident classification and routing,
Jira Service Management integration, RAG advisory capabilities, idempotency, failure handling, reconciliation, and notification integration.
For each block, ChatGPT provided technical explanations, implementation guidance, and code suggestions.
The author reviewed the proposed designs, made engineering decisions, created and integrated the source files locally, configured the services,
and performed builds and tests incrementally.

Integration issues, API errors, workflow execution failures, test results, and design questions were examined collaboratively.
Implementation decisions were reviewed against the established requirements, architectural boundaries, and documented limitations before proceeding to
subsequent development stages.

ChatGPT was not granted direct access to the author's GitHub repository or local WSL Ubuntu development environment.
The author retained control of the repository, source files, infrastructure configuration, service execution, workflow configuration, testing,
evidence collection, and Git operations throughout the project.

This process was intended not only to produce an integrated automation prototype, but also to establish a clear understanding of its architecture,
component interactions, API contracts, execution lifecycle, failure-handling mechanisms, validation strategy, testing evidence, limitations, and engineering decisions.

The resulting project represents a collaborative development process in which the human author directed the work, made and approved engineering decisions,
maintained the implementation, and verified the system, with ChatGPT serving as a technical discussion, design, debugging, and implementation assistant.

This is an independent project and is not an official OpenAI product, endorsement, or partnership.

## Technical Details

- **Workflow automation platform:** n8n
- **ITSM integration:** Jira Service Management (JSM) REST API
- **RAG service:** Python, FastAPI, LangGraph, LangChain, and Chroma
- **Embedding model:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Workflow orchestration:** n8n nodes, conditional routing, HTTP integrations, and execution-state management
- **Programming languages:** JavaScript (n8n Code nodes) and Python
- **Containerization:** Docker and Docker Compose
- **Email integration:** SMTP with Mailpit for local message capture
- **Data formats:** JSON, YAML, Markdown, and XLSX
- **API communication:** HTTP/REST and SMTP
- **Idempotency and recovery:** Execution-state tracking, duplicate-request handling, failure normalization, and JSM outcome reconciliation
- **Testing:** Functional workflow testing, HTTP/cURL payload execution, RAG service verification, shell-based service checks, and
  targeted production-webhook smoke testing
- **Evidence and reporting:** Execution logs, API responses, JSM records, Mailpit captures, screenshots, test payloads, and a consolidated test register
- **Development environment:** Ubuntu 26.04.1 LTS under WSL
- **Deployment scope:** Local development and testing environment; external Jira Service Management cloud integration
- **Agent Integration Facade:** Interface/mock prototype only; no live agent runtime or MCP integration

## License

This project is distributed under the [MIT License](LICENSE).

Copyright (c) 2026 Ayush Vats.
