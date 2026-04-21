# Stock Intelligence Architecture

## Positioning

This project should be presented as:

`A multi-agent stock intelligence platform with explainable decision support, not a guaranteed prediction engine.`

That framing is stronger technically and safer in research settings.

## Agents

- `technical-analysis-agent`
- `sentiment-analysis-agent`
- `macro-risk-agent`
- `portfolio-strategy-agent`
- `supervisor-agent`

## A2A orchestration

1. Technical, sentiment, and macro agents work as specialist agents.
2. Portfolio strategy agent synthesizes trade posture and sizing logic.
3. Supervisor agent resolves conflicts and produces the final stance.
4. Human review remains the final step before action.

## MCP servers

- `market-data-mcp`
- `news-intelligence-mcp`
- `macro-risk-mcp`
- `portfolio-mcp`

These are modeled explicitly as MCP-compatible tool contracts in the API.

## Google-aligned production path

- ADK for multi-agent orchestration
- Vertex AI Gemini for LLM-backed reasoning
- BigQuery for historical factors and backtesting snapshots
- Cloud Scheduler for data refresh
- Cloud Run for backend
- Firebase Hosting for frontend
- Cloud Logging and Monitoring for tracing and production support

## Research message

The strongest description is:

`I designed a GCP-first multi-agent market intelligence system using explicit A2A orchestration, MCP tool contracts, explainable scoring, human-in-the-loop controls, and a production path to Google ADK and Vertex AI.`
