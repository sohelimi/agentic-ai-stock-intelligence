# GCP Research Studio

`GCP Research Studio` is an agentic AI web app that turns a messy business or technical prompt into:

- a clarified objective
- a step-by-step plan
- evidence pulled from a local knowledge pack
- a proposed solution architecture
- concrete next actions
- an explicit A2A handoff trace
- an MCP tool catalog for enterprise integrations

## Interview value

This project demonstrates:

- agent orchestration
- agent-to-agent coordination
- MCP-style enterprise tool integration
- retrieval-augmented synthesis
- deterministic fallback behavior
- clean API design
- cloud-native deployment on GCP

## Architecture

- Frontend: static HTML/CSS/JS
- Backend: FastAPI on Cloud Run
- Optional model integration: Gemini, OpenAI, or another provider later
- Default mode: `demo`
- A2A pattern: `intake -> planner -> retrieval -> synthesis`
- MCP pattern: CRM, knowledge-base, and delivery tool contracts

## Run locally

### Backend

```bash
cd gcp-research-studio/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

### Frontend

Open `frontend/index.html` in a browser, or serve it with any static file server.

Set the API base URL in `frontend/app.js` before deployment.

## Deploy

- Backend: Cloud Run
- Frontend: Firebase Hosting
- Subdomain: `research.deltatechus.com`

See [backend/cloudrun-deploy.md](/Users/sohel/Documents/Python/AgenticAIClaude/gcp-research-studio/backend/cloudrun-deploy.md).
