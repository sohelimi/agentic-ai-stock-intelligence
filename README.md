# Agentic AI Research Projects

This repository contains a set of open-source Agentic AI research applications focused on multi-agent orchestration, MCP-style tool integration, cloud deployment, and customer-facing user interfaces.

The flagship project is `gcp-stock-intelligence`, a GCP-first multi-agent stock intelligence platform deployed under:

[https://markets.deltatechus.com](https://markets.deltatechus.com)

## Project Portfolio

| Project | Cloud | Purpose | Status |
| --- | --- | --- | --- |
| `gcp-stock-intelligence` | GCP | Multi-agent stock intelligence and signal synthesis | Deployed |
| `gcp-research-studio` | GCP | Research planning, retrieval, and solution synthesis | Scaffolded |
| `aws-ticket-triage-agent` | AWS | Support ticket triage and workflow planning | Scaffolded |

## Why This Repository Is Valuable

This repository demonstrates more than a basic chatbot. It shows how agentic systems can be structured as coordinated teams with separate responsibilities, traceable handoffs, cloud-native APIs, and clear UI output.

Core strengths:

- Multi-agent design with specialist agents and supervisor agents.
- A2A-style orchestration with explicit handoff traces.
- MCP-style tool contracts for market data, news, macro, portfolio risk, CRM, and knowledge-base integrations.
- Deterministic fallback logic so demos remain stable even when LLM quota is unavailable.
- Optional Gemini integration for reasoning synthesis.
- Graphical web interfaces deployed with low-cost serverless hosting.
- Research-ready docs, architecture diagrams, and cloud deployment guides.

## Flagship App: GCP Stock Intelligence

`gcp-stock-intelligence` is an explainable decision-support platform for stock research. It is intentionally not framed as a guaranteed prediction engine. Instead, it demonstrates how multiple agents can analyze different dimensions of a ticker and produce a structured, risk-aware research report.

User inputs:

- stock symbol
- time horizon
- portfolio objective
- optional notes or catalysts

Output:

- final stance
- confidence score
- risk posture
- trend chart
- news-watch narratives
- technical, sentiment, macro, and portfolio signal cards
- A2A workflow trace
- MCP tool catalog
- downloadable report

## Agent Team

### Technical Analysis Agent

Evaluates trend and momentum. The scoring changes by selected time horizon:

- `swing` emphasizes momentum.
- `position` balances trend and momentum.
- `long-term` emphasizes durable trend.

This agent is intentionally deterministic because price math should be auditable.

### Sentiment Analysis Agent

Evaluates narrative tone, catalyst sensitivity, and news-watch themes. In the current demo it uses modeled ticker-specific news signals, with an MCP-compatible path for a real `news.search_company` tool.

Future upgrade path:

- connect Finnhub, Alpha Vantage, Polygon, or another news source
- summarize headlines with Gemini
- store headline embeddings for retrieval

### Macro Risk Agent

Evaluates volatility, market regime fit, and downside asymmetry. The scoring changes by time horizon:

- short-term horizons penalize volatility more heavily
- long-term horizons weight macro regime more heavily

### Portfolio Strategy Agent

Combines specialist outputs into a portfolio-aware action stance. The scoring changes by objective:

- `growth` weights technical and sentiment signals more heavily
- `capital preservation` weights macro safety and volatility control more heavily
- `income` emphasizes stability
- `high conviction` allows more risk but still applies guardrails

### Supervisor Agent

Reconciles the specialist agents into the final stance, confidence score, risk posture, and suggested action. Gemini can be used here for reasoning synthesis, while deterministic fallback keeps the system reliable.

## A2A Orchestration

The stock app follows this agent-to-agent flow:

```mermaid
flowchart LR
    user["User<br/>Ticker + Horizon + Objective"] --> ui["Frontend<br/>Firebase Hosting"]
    ui --> api["Backend<br/>Cloud Run + FastAPI"]

    api --> technical["Technical Analysis Agent"]
    api --> sentiment["Sentiment Analysis Agent"]
    api --> macro["Macro Risk Agent"]

    technical --> strategy["Portfolio Strategy Agent"]
    sentiment --> strategy
    macro --> strategy

    strategy --> supervisor["Supervisor Agent"]
    supervisor --> report["Decision Console<br/>KPIs + Chart + News + Report"]
```

The user can see the workflow trace in the response, which makes the orchestration explainable instead of hidden inside one large prompt.

## MCP Tool Contracts

The app models MCP-compatible tool boundaries so each agent can call domain-specific capabilities through a standard contract.

| MCP Tool | Used By | Purpose |
| --- | --- | --- |
| `marketdata.get_price_bars` | Technical agent | Fetch OHLCV bars for trend and momentum |
| `news.search_company` | Sentiment agent | Fetch headlines, press releases, analyst tone |
| `macro.get_regime_snapshot` | Macro-risk agent | Fetch rates, volatility, sector regime |
| `portfolio.run_risk_checks` | Portfolio agent | Evaluate sizing, stop discipline, exposure |

Current implementation uses deterministic demo data for reliability and low cost. The architecture is ready for real MCP servers.

## RAG Strategy

The repository includes a RAG-ready architecture even though the stock app currently runs without a paid retrieval backend.

Planned RAG path:

1. Ingest company filings, earnings transcripts, analyst notes, and research documents.
2. Chunk and embed documents by ticker, topic, and date.
3. Store embeddings in a vector store or BigQuery-backed retrieval layer.
4. Let the sentiment and supervisor agents retrieve relevant evidence.
5. Return citations in the final research report.

Suggested components:

- LangChain or LlamaIndex for document loaders and retriever wrappers.
- BigQuery for structured market and factor data.
- Cloud Storage for raw documents.
- Vertex AI embeddings or another embedding provider.
- Gemini for synthesis over retrieved evidence.

## Tech Stack

### Frontend

- HTML, CSS, vanilla JavaScript
- Firebase Hosting
- Custom domain support
- Downloadable report generation
- Responsive dashboard UI

### Backend

- Python
- FastAPI
- Pydantic response models
- Cloud Run
- CORS configuration for local and hosted frontends
- Deterministic agent scoring with optional Gemini synthesis

### AI and Agent Layer

- Specialist agent functions
- Supervisor orchestration
- A2A handoff trace
- MCP-style tool catalog
- Gemini Developer API integration path
- Google ADK production upgrade path

### Cloud

- Cloud Run for the API
- Firebase Hosting for the UI
- Google Cloud project deployment
- Custom domain: `markets.deltatechus.com`

## Repository Layout

```text
gcp-stock-intelligence/
  backend/
    app/
      main.py
      config.py
      gemini_client.py
    Dockerfile
    requirements.txt
  frontend/
    index.html
    styles.css
    app.js
    config.js

gcp-research-studio/
aws-ticket-triage-agent/
docs/
```

## Running The Stock App Locally

Backend:

```bash
cd gcp-stock-intelligence/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8090
```

Frontend:

```bash
cd gcp-stock-intelligence/frontend
python3 -m http.server 5500
```

Open:

[http://127.0.0.1:5500](http://127.0.0.1:5500)

## Environment

Use `.env.example` as the template.

```env
APP_MODE=demo
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,https://markets.deltatechus.com
PORT=8080
```

Use `APP_MODE=gemini` only when a valid Gemini API key is configured.

## Deployment

The deployed stock app uses:

- frontend: Firebase Hosting
- backend: Cloud Run
- domain: `markets.deltatechus.com`
- model path: Gemini Developer API

See:

- [Deployment plan](docs/deployment-plan.md)
- [Custom domains](docs/custom-domains.md)
- [Stock intelligence architecture](docs/stock-intelligence-architecture.md)
- [Stock intelligence flow](docs/stock-intelligence-flow.md)

## Future Improvements

- Add real market data and news APIs.
- Add a true MCP server for market/news tools.
- Add RAG over filings, transcripts, and research notes.
- Add peer comparison by sector.
- Add saved watchlists and persisted reports.
- Add backtesting for signal combinations.
- Add auth and user-specific saved research.
