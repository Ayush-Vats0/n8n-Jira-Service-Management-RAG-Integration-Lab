# Contributing

Thank you for your interest in contributing to the n8n–Jira Service Management–RAG Integration Lab.

Contributions such as bug reports, architectural discussions, documentation improvements, testing, workflow enhancements, and code changes are welcome.

## 1. Before Contributing

Please review the project's documentation before proposing changes, particularly:

- `README.md`
- `docs/` — architecture, design decisions, workflow documentation, and operational guidance
- `rag-service/README.md`
- `test-results/test-results.md`
- `test-results/` — functional test evidence and production smoke-test documentation
- `demos/n8n/` — workflow exports and integration resources

These materials describe the project's architecture, scope, component boundaries, integration behaviour, testing methodology, and known limitations.

For substantial architectural, workflow, or behavioural changes, please open an issue or discussion before implementation.

## 2. Project Scope

The project is an integrated IT incident automation and knowledge-retrieval lab combining n8n, Jira Service Management (JSM), and
a Python-based Retrieval-Augmented Generation (RAG) advisory service.

The V2 implementation includes:

- Webhook-based incident intake and payload validation.
- Deterministic incident classification and priority-based routing.
- Jira Service Management integration for incident and access-request creation.
- Idempotency controls and execution-state tracking.
- Failure handling and reconciliation for ambiguous API outcomes.
- A FastAPI-based RAG service using LangChain, LangGraph, ChromaDB, and Sentence Transformers.
- Advisory knowledge retrieval for incident-related context.
- Email notification integration tested using Mailpit.
- Functional testing, production smoke testing, and supporting evidence documentation.
- An Agent Integration Facade prototype demonstrating a potential integration boundary.

The RAG service is advisory only. It does not independently determine operational decisions, approve requests, create or modify tickets,
perform remediation, or control workflow execution.

The Agent Integration Facade is a prototype and does not constitute a live autonomous agent runtime, MCP integration, or production orchestration layer.

The project was developed and tested in a local Ubuntu WSL environment. n8n, the RAG service, and Mailpit run locally, while Jira Service Management
is an external cloud service.

The project does not currently provide production enterprise deployment, high availability, load-tested scalability, comprehensive security validation,
or formal verification.

Contributions should respect the documented V2 scope, integration boundaries, and known limitations.

## 3. Code and Workflow Contributions

When submitting code or workflow changes:

- Keep changes focused on a clearly defined issue or improvement.
- Follow the existing Python, JavaScript, and shell scripting patterns.
- Preserve the separation between deterministic n8n workflow execution and RAG-based advisory retrieval.
- Preserve established API request and response contracts.
- Maintain idempotency and execution-state consistency.
- Preserve failure-handling and reconciliation behaviour.
- Avoid introducing unintended duplicate ticket creation or repeated side effects.
- Keep environment-specific configuration separate from reusable implementation.
- Never commit credentials, API tokens, passwords, private keys, or other secrets.
- Use synthetic test data and avoid exposing real user, requester, or incident information.
- Include appropriate tests for behavioural changes.
- Update relevant documentation when implementation behaviour, interfaces, or workflow structure changes.
- Avoid unrelated refactoring in narrowly scoped contributions.

Changes to incident classification, routing, JSM integration, idempotency, failure handling, reconciliation, or RAG retrieval should be
accompanied by appropriate verification.

Changes to the RAG advisory boundary must not transfer operational authority from the deterministic workflow to the retrieval service.

## 4. Testing and Verification

Before submitting a contribution, review the existing test documentation and run the relevant verification procedures.

The project includes:

- Shell-based functional test scripts.
- n8n webhook-based integration testing.
- RAG service health and query verification.
- JSM integration and reconciliation scenarios.
- Production smoke-test evidence.
- Supporting execution logs, screenshots, and test records.

Refer to `test-results/test-results.md` and the relevant test scripts for the applicable procedures.

Contributions should not introduce regressions in existing workflow behaviour, API contracts, idempotency controls, or RAG retrieval behaviour.

Please include the verification performed when describing your changes.

Production smoke tests and tests that create external JSM tickets or trigger notifications should only be executed deliberately, with the appropriate
environment and test data.

## 5. Bug Reports

When reporting a bug, include:

- A clear description of the problem.
- Steps to reproduce it.
- Expected behaviour.
- Actual behaviour.
- Relevant error messages or logs.
- Affected workflow node, API endpoint, or RAG component, where applicable.
- Operating system and environment details when relevant.
- Relevant test results, where available.

For integration issues, include the relevant HTTP status code, sanitized request/response details, and n8n execution information.

Do not include credentials, authentication headers, API tokens, or sensitive external-system data in bug reports.

## 6. Pull Requests

A pull request should include:

- A concise explanation of the problem being addressed.
- A description of the implementation.
- Relevant testing and verification results.
- Workflow export updates, where applicable.
- Documentation and evidence updates, where applicable.
- Any architectural, integration, or operational implications.

Keep each pull request focused. Changes to established workflow contracts, integration boundaries, or failure-recovery behaviour must be explicitly documented.

## 7. Attribution and Contributions

The project was originally conceived, architected, designed, and developed by **Ayush Vats**.

Contributors retain copyright in their respective original contributions.

Accepted contributions may be acknowledged in the project's contributor records and Git history.

Please ensure that you have the right to submit any code, documentation, workflow definitions, or other material you contribute under the project's MIT License.

By submitting a contribution, you agree that your contribution may be distributed under the MIT License.

## 8. License

The n8n–Jira Service Management–RAG Integration Lab is distributed under the [MIT License](LICENSE).

Contributions accepted into the project are intended to be distributed under the same license.

Thank you for helping improve the project.
