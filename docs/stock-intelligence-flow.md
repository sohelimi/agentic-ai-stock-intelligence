# Stock Intelligence Flow

This project demonstrates a GCP-first Agentic AI architecture for stock decision support. It is designed as an interview artifact for A2A orchestration, MCP-style integration, cloud deployment, and explainable UI output.

```mermaid
flowchart TD
    input["User Input<br/>symbol, horizon, objective, notes"] --> frontend["Firebase Hosting<br/>markets.deltatechus.com"]
    frontend --> backend["Cloud Run API<br/>FastAPI"]

    backend --> router["A2A Orchestrator"]

    router --> tech["technical-analysis-agent<br/>trend, momentum, trend chart"]
    router --> news["sentiment-analysis-agent<br/>news watch, tone, catalysts"]
    router --> macro["macro-risk-agent<br/>volatility, regime, horizon risk"]

    tech --> strategy["portfolio-strategy-agent<br/>objective-aware score"]
    news --> strategy
    macro --> strategy

    strategy --> supervisor["supervisor-agent<br/>stance, confidence, guardrails"]
    supervisor --> response["Decision Console<br/>KPIs, charts, report download"]

    tech -. "MCP tool contract" .-> marketData["marketdata.get_price_bars"]
    news -. "MCP tool contract" .-> newsSearch["news.search_company"]
    macro -. "MCP tool contract" .-> macroData["macro.get_regime_snapshot"]
    strategy -. "MCP tool contract" .-> portfolioRisk["portfolio.run_risk_checks"]

    supervisor -. "optional LLM synthesis" .-> gemini["Gemini Developer API"]
```

## How Selection Changes The Result

- `Time horizon` changes technical weighting, macro-risk weighting, sentiment timing bias, and trend chart labels.
- `Portfolio objective` changes portfolio strategy weights, volatility penalty, confidence shift, and guardrails.
- `Symbol` changes company profile, modeled market features, trend series, and news-watch narratives.

## Why This Maps To The Role

- A2A orchestration is visible through specialist agents and supervisor handoff.
- MCP is represented through tool contracts for market data, news, macro context, and portfolio risk checks.
- The frontend is customer-facing and deployed through Firebase Hosting.
- The backend is deployed on Cloud Run and designed for low-cost serverless operation.
- Gemini is used for reasoning synthesis while deterministic scoring keeps the system reliable under free-tier limits.
