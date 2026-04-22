# GCP Stock Intelligence

`GCP Stock Intelligence` is a GCP-first Agentic AI research platform for market signal synthesis. It uses a team of specialized agents to analyze a stock symbol, reconcile conflicting signals, and produce an explainable decision-support report.

Live app:

[https://markets.deltatechus.com](https://markets.deltatechus.com)

This is not a guaranteed stock prediction engine. It is a research system that demonstrates multi-agent orchestration, MCP-style integration, RAG-ready architecture, cloud deployment, and explainable UI design.

## What The App Does

The user selects:

- stock symbol
- time horizon
- portfolio objective
- optional notes or catalysts

The backend then runs a multi-agent workflow and returns:

- final stance
- confidence score
- risk posture
- trend chart
- ticker-specific news-watch narratives
- signal cards from each specialist agent
- risk guardrails
- A2A workflow trace
- MCP tool catalog
- downloadable research report

## Agent Functionality

### `technical-analysis-agent`

Purpose:

- evaluate trend strength
- evaluate momentum
- provide the price-action component of the signal
- generate a trend-series view for the selected ticker

Behavior:

- `swing` horizon weights momentum more heavily
- `position` horizon balances trend and momentum
- `long-term` horizon weights durable trend more heavily

Why deterministic:

Technical scoring is intentionally code-driven so price calculations remain auditable and do not depend on LLM hallucination.

### `sentiment-analysis-agent`

Purpose:

- evaluate narrative tone
- interpret headline themes
- account for user notes such as earnings, product launches, or volatility concerns
- produce ticker-specific news-watch items

Current implementation:

- uses deterministic ticker-specific news themes
- applies horizon-based sentiment timing adjustments
- exposes an MCP-compatible tool path for `news.search_company`

Future implementation:

- connect real news APIs
- summarize headline clusters with Gemini
- use RAG over earnings transcripts and analyst notes

### `macro-risk-agent`

Purpose:

- evaluate volatility
- evaluate macro/regime fit
- measure downside asymmetry
- provide risk pressure against the stock-specific thesis

Behavior:

- short horizons penalize volatility more heavily
- long-term horizons weight macro regime more heavily
- capital-preservation workflows become stricter about risk

### `portfolio-strategy-agent`

Purpose:

- combine technical, sentiment, and macro outputs
- apply the user's portfolio objective
- recommend action posture and sizing discipline

Objective-aware behavior:

- `growth`: higher technical and sentiment weighting
- `balanced growth`: balanced multi-factor weighting
- `capital preservation`: heavier macro and volatility protection
- `income`: stability-oriented scoring
- `high conviction`: higher risk tolerance, but still requires guardrails

### `supervisor-agent`

Purpose:

- reconcile specialist agent outputs
- resolve conflicts between signals
- produce final stance, confidence, risk posture, and suggested action
- optionally use Gemini for reasoning synthesis

Fallback:

- if Gemini is unavailable or quota-limited, deterministic output still returns a complete report

## A2A Interaction Flow

```mermaid
flowchart LR
    input["User Input<br/>symbol, horizon, objective, notes"] --> api["FastAPI Orchestrator<br/>Cloud Run"]

    api --> technical["technical-analysis-agent"]
    api --> sentiment["sentiment-analysis-agent"]
    api --> macro["macro-risk-agent"]

    technical --> strategy["portfolio-strategy-agent"]
    sentiment --> strategy
    macro --> strategy

    strategy --> supervisor["supervisor-agent"]
    supervisor --> ui["Decision Console<br/>KPIs, trend, news, report"]

    technical -. handoff .-> supervisor
    sentiment -. handoff .-> supervisor
    macro -. handoff .-> supervisor
```

The important point is separation of responsibility. Each agent owns a specific research domain, then hands structured output to downstream agents. The UI exposes the handoff trace so the system is explainable.

## MCP Tool Contracts

The app models MCP-compatible tool boundaries. The current implementation uses deterministic demo data, but the interfaces are structured so real MCP servers can be connected later.

| Tool | Agent | Purpose |
| --- | --- | --- |
| `marketdata.get_price_bars` | technical-analysis-agent | Fetch OHLCV bars for indicators |
| `news.search_company` | sentiment-analysis-agent | Fetch recent headlines and analyst tone |
| `macro.get_regime_snapshot` | macro-risk-agent | Fetch volatility, rates, sector regime |
| `portfolio.run_risk_checks` | portfolio-strategy-agent | Evaluate sizing and exposure constraints |

Example MCP upgrade path:

```text
Agent -> MCP Client -> MCP Server -> External System
```

External systems could include market data APIs, news providers, BigQuery datasets, CRM systems, or internal research databases.

## RAG Design

The stock app is RAG-ready. The current version does not require a paid vector database, but the architecture leaves a clean path for retrieval-augmented research.

Potential RAG sources:

- 10-K and 10-Q filings
- earnings call transcripts
- investor presentations
- analyst notes
- internal research memos
- news archives

RAG pipeline:

1. Ingest documents into Cloud Storage.
2. Chunk by ticker, section, fiscal period, and topic.
3. Generate embeddings with Vertex AI embeddings or another embedding provider.
4. Store vectors in a vector database, BigQuery vector search, or managed retrieval layer.
5. Let agents retrieve evidence before synthesis.
6. Return cited evidence in the final report.

Recommended libraries:

- LangChain for loaders, splitters, and retriever wrappers
- LlamaIndex for document indexing and citation-heavy retrieval
- BigQuery for structured financial factors and historical feature tables
- Gemini for final synthesis over retrieved evidence

## Tech Stack

### Frontend

- HTML
- CSS
- vanilla JavaScript
- Firebase Hosting
- custom domain support
- responsive dashboard UI
- client-side report download

### Backend

- Python
- FastAPI
- Pydantic models
- Cloud Run
- Dockerfile deployment
- CORS configuration
- environment-based runtime mode

### AI Layer

- deterministic specialist agents
- optional Gemini synthesis
- MCP-style tool catalog
- A2A handoff trace
- future path to Google ADK

### Google Cloud

- Cloud Run for backend API
- Firebase Hosting for frontend
- Gemini Developer API for model calls
- Cloud Logging and Monitoring as production path
- BigQuery as future analytics and retrieval path
- Cloud Scheduler as future refresh path

## API Response Shape

The `/api/analyze` endpoint returns structured JSON including:

- `symbol`
- `company_name`
- `sector`
- `market_style`
- `final_stance`
- `confidence`
- `risk_level`
- `best_horizon`
- `ticker_thesis`
- `suggested_action`
- `signal_cards`
- `trend_series`
- `recent_news`
- `guardrails`
- `steps`
- `agent_network`
- `mcp_tools`

This response shape is intentionally UI-friendly and research-friendly.

## Local Setup

### Environment

Copy `.env.example` to `.env` inside this folder.

```env
APP_MODE=demo
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,https://markets.deltatechus.com
PORT=8080
```

For Gemini mode:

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

### Frontend

```bash
cd gcp-stock-intelligence/frontend
python3 -m http.server 5500
```

Open:

[http://127.0.0.1:5500](http://127.0.0.1:5500)

## Deployment

Backend:

- Cloud Run
- container source: `gcp-stock-intelligence/backend`
- public API endpoint
- environment variables provided through deployment config

Frontend:

- Firebase Hosting
- public directory: `gcp-stock-intelligence/frontend`
- custom domain: `markets.deltatechus.com`

## Research Value

This project is valuable because it shows the full shape of a real agentic application:

- specialist agents instead of one generic prompt
- explicit A2A handoffs
- MCP-style integration boundaries
- deterministic and LLM-backed paths
- cloud-native deployment
- graphical interface
- downloadable output
- explainable scoring and guardrails
- clear upgrade path to RAG and real enterprise data sources

## Future Roadmap

- Connect a real market data API.
- Connect a real news API.
- Implement actual MCP servers for market data and news.
- Add LangChain or LlamaIndex RAG over filings and transcripts.
- Add peer comparison.
- Add watchlists and saved reports.
- Add Firestore persistence.
- Add auth.
- Add backtesting for similar signal combinations.
