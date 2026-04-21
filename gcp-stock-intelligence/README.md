# GCP Stock Intelligence

`GCP Stock Intelligence` is a GCP-first multi-agent market analysis platform designed for interview demos.

It is intentionally framed as a **stock intelligence and signal synthesis tool**, not a guaranteed prediction engine.

## What it does

It takes a stock symbol, time horizon, and portfolio objective, then coordinates multiple specialized agents:

- `technical-analysis-agent`
- `sentiment-analysis-agent`
- `macro-risk-agent`
- `portfolio-strategy-agent`
- `supervisor-agent`

The system returns:

- technical signal summary
- news and sentiment view
- macro and volatility risk view
- combined trade stance
- confidence score
- risk controls
- explicit A2A handoff trace
- MCP tool catalog

## Why this is a strong interview project

It maps closely to the job:

- A2A orchestration with specialized agents
- MCP-style tool integration
- Python backend
- customer-facing graphical interface
- GCP-first deployment model
- scalable path to Vertex AI and Google ADK

## Google-aligned architecture

- Frontend: Firebase Hosting
- Backend: FastAPI on Cloud Run
- Model-ready path: Vertex AI Gemini or Google ADK integration
- Data-ready path: BigQuery, Cloud Scheduler, Cloud Storage
- Observability-ready path: Cloud Logging and Cloud Monitoring

## Agentic AI flow

```mermaid
flowchart LR
    user["User<br/>Ticker + Horizon + Objective"] --> ui["Firebase Hosting<br/>Stock Intelligence UI"]
    ui --> api["Cloud Run<br/>FastAPI Orchestrator"]

    api --> technical["Technical Analysis Agent<br/>trend + momentum"]
    api --> sentiment["Sentiment Analysis Agent<br/>news + narrative tone"]
    api --> macro["Macro Risk Agent<br/>regime + volatility"]

    technical --> strategy["Portfolio Strategy Agent<br/>objective-aware sizing"]
    sentiment --> strategy
    macro --> strategy

    strategy --> supervisor["Supervisor Agent<br/>final stance + confidence"]
    supervisor --> report["Decision Console<br/>KPIs + trend chart + news watch"]

    technical -. MCP .-> marketTool["marketdata.get_price_bars"]
    sentiment -. MCP .-> newsTool["news.search_company"]
    macro -. MCP .-> macroTool["macro.get_regime_snapshot"]
    strategy -. MCP .-> riskTool["portfolio.run_risk_checks"]

    supervisor -. optional .-> gemini["Gemini API<br/>reasoning synthesis"]
```

The important design point is that the agents do not all do the same work. Technical analysis stays deterministic, sentiment focuses on news and catalyst interpretation, macro-risk changes with horizon, and portfolio strategy changes with the user's objective.

## Local run

## Environment

Copy `.env.example` to `.env` inside [gcp-stock-intelligence](/Users/sohel/Documents/Python/AgenticAIClaude/gcp-stock-intelligence) and set the values you need.

### Demo mode

```env
APP_MODE=demo
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,https://markets.deltatechus.com
PORT=8080
```

### Gemini-ready mode

```env
APP_MODE=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,https://markets.deltatechus.com
PORT=8080
```

### Backend

```bash
cd gcp-stock-intelligence/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8090
```

If `APP_MODE=gemini` but `GEMINI_API_KEY` is empty, the app safely falls back to deterministic demo behavior.

### Frontend

Open `frontend/index.html` in a browser. For local development, `frontend/config.js` already points to `http://127.0.0.1:8090`.

For production, update `frontend/config.js` to the deployed Cloud Run URL. A sample is included in `frontend/config.production.js.example`.

## Suggested subdomain

`markets.deltatechus.com`

## Deployment

See [backend/cloudrun-deploy.md](/Users/sohel/Documents/Python/AgenticAIClaude/gcp-stock-intelligence/backend/cloudrun-deploy.md).
