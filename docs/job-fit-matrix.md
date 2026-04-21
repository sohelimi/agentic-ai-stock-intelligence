# Job Fit Matrix

This document maps the repository to the requirements in the Agentic AI Developer role.

## Covered directly in code

### Agentic AI development

- `gcp-research-studio/backend/app/main.py` implements a staged agent pipeline.
- `aws-ticket-triage-agent/backend/app.py` implements a multi-agent support workflow.

### A2A orchestration

- GCP project: `intake-agent -> planner-agent -> retrieval-agent -> synthesis-agent`
- AWS project: `ticket-classifier -> retrieval-agent -> response-agent -> workflow-agent`

Each handoff is explicit in the returned JSON payload and visible in the UI.

### MCP concepts

Both apps expose an explicit MCP tool catalog in their responses, including:

- server identity
- tool name
- purpose
- input/output contract

This is enough to discuss MCP architecture credibly in a research review, even in demo mode.

### Software development in Python

- FastAPI service on GCP
- AWS Lambda handler on AWS
- structured JSON APIs
- documented deployment artifacts

### APIs, integration, and cloud services

- Cloud Run, Firebase Hosting, Lambda Function URL, Amplify Hosting
- integration targets and enterprise systems are modeled explicitly
- CORS, serverless deployment, and API-first frontend integration are included

### Rapid prototyping

- both apps can run in deterministic demo mode with no paid model dependency
- architecture leaves a clean swap point for real LLMs later

## Partially covered and easy next upgrades

### Real framework integrations

Current repo uses deterministic orchestration so it is cheap and easy to demo.

Add next:

- OpenAI or Anthropic model adapters
- LangChain or LlamaIndex retriever wrappers
- a real MCP server implementation for one enterprise source

### Enterprise reliability

Current repo models reliability concerns but does not yet include:

- auth
- persistent storage
- retries and circuit breakers
- tracing and metrics export

These are straightforward phase-2 improvements.

## Research positioning

The right claim is:

"I built two end-to-end agentic AI systems with explicit A2A orchestration, MCP-style tool contracts, graphical interfaces, cloud deployment targets, and enterprise integration patterns. They run in low-cost demo mode now and are structured so real LLM and MCP backends can be attached cleanly."
