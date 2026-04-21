from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import get_settings
from .gemini_client import supervisor_summary_with_gemini


class StockRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=10)
    horizon: str = Field(default="swing", max_length=50)
    objective: str = Field(default="balanced growth", max_length=200)
    notes: str = Field(default="", max_length=2000)


class AgentStep(BaseModel):
    name: str
    agent: str
    summary: str
    tool_calls: list[str] = Field(default_factory=list)


class SignalCard(BaseModel):
    agent: str
    score: int
    stance: str
    headline: str
    detail: str
    rationale: list[str]


class TrendPoint(BaseModel):
    label: str
    value: float


class NewsItem(BaseModel):
    headline: str
    tone: str
    implication: str


class RiskGuardrail(BaseModel):
    name: str
    guidance: str


class MCPTool(BaseModel):
    tool_name: str
    server: str
    description: str
    input_schema: list[str]
    output_schema: list[str]


class AgentNode(BaseModel):
    agent_id: str
    role: str
    handoff_to: list[str]
    objective: str


class StockResponse(BaseModel):
    symbol: str
    company_name: str
    sector: str
    market_style: str
    title: str
    final_stance: str
    confidence: int
    risk_level: str
    best_horizon: str
    executive_summary: str
    ticker_thesis: str
    strongest_signal: str
    weakest_signal: str
    suggested_action: str
    runtime_mode: str
    model_provider: str
    signal_cards: list[SignalCard]
    trend_series: list[TrendPoint]
    recent_news: list[NewsItem]
    risks: list[str]
    guardrails: list[RiskGuardrail]
    steps: list[AgentStep]
    agent_network: list[AgentNode]
    mcp_tools: list[MCPTool]
    google_stack: list[str]
    execution_notes: list[str]


PRICE_PROFILES = {
    "NVDA": {"trend": 88, "momentum": 84, "volatility": 78, "sentiment": 86, "macro": 63},
    "AAPL": {"trend": 72, "momentum": 68, "volatility": 42, "sentiment": 66, "macro": 71},
    "TSLA": {"trend": 61, "momentum": 74, "volatility": 91, "sentiment": 57, "macro": 49},
    "MSFT": {"trend": 79, "momentum": 73, "volatility": 38, "sentiment": 75, "macro": 76},
    "GOOGL": {"trend": 77, "momentum": 69, "volatility": 44, "sentiment": 71, "macro": 74},
    "COST": {"trend": 74, "momentum": 61, "volatility": 31, "sentiment": 67, "macro": 73},
    "AVGO": {"trend": 65, "momentum": 62, "volatility": 55, "sentiment": 60, "macro": 58},
    "RDW": {"trend": 54, "momentum": 49, "volatility": 72, "sentiment": 56, "macro": 51},
}

COMPANY_PROFILES = {
    "NVDA": {"company_name": "NVIDIA", "sector": "Semiconductors", "market_style": "High-growth AI leader"},
    "AAPL": {"company_name": "Apple", "sector": "Consumer technology", "market_style": "Mega-cap compounder"},
    "TSLA": {"company_name": "Tesla", "sector": "EVs and autonomy", "market_style": "High-volatility growth"},
    "MSFT": {"company_name": "Microsoft", "sector": "Enterprise software", "market_style": "Quality compounder"},
    "GOOGL": {"company_name": "Alphabet", "sector": "Internet platforms", "market_style": "Platform cash-flow leader"},
    "COST": {"company_name": "Costco Wholesale", "sector": "Consumer staples retail", "market_style": "Defensive compounder"},
    "AVGO": {"company_name": "Broadcom", "sector": "Semiconductors", "market_style": "Infrastructure compounder"},
    "RDW": {"company_name": "Redwire", "sector": "Space infrastructure", "market_style": "Speculative small-cap innovator"},
}

HORIZON_PROFILES = {
    "swing": {
        "label": "Swing",
        "trend_weight": 0.38,
        "momentum_weight": 0.62,
        "macro_weight": 0.35,
        "volatility_weight": 0.65,
        "sentiment_boost": 4,
        "risk_tolerance_shift": -4,
    },
    "position": {
        "label": "Position",
        "trend_weight": 0.55,
        "momentum_weight": 0.45,
        "macro_weight": 0.55,
        "volatility_weight": 0.45,
        "sentiment_boost": 1,
        "risk_tolerance_shift": 0,
    },
    "long-term": {
        "label": "Long-term",
        "trend_weight": 0.7,
        "momentum_weight": 0.3,
        "macro_weight": 0.7,
        "volatility_weight": 0.3,
        "sentiment_boost": -2,
        "risk_tolerance_shift": 5,
    },
}

OBJECTIVE_PROFILES = {
    "balanced growth": {
        "technical_weight": 0.42,
        "sentiment_weight": 0.2,
        "macro_weight": 0.28,
        "risk_penalty": 0.1,
        "confidence_shift": 0,
        "risk_tolerance_shift": 0,
    },
    "growth": {
        "technical_weight": 0.48,
        "sentiment_weight": 0.26,
        "macro_weight": 0.18,
        "risk_penalty": 0.08,
        "confidence_shift": 2,
        "risk_tolerance_shift": 4,
    },
    "capital preservation": {
        "technical_weight": 0.25,
        "sentiment_weight": 0.1,
        "macro_weight": 0.45,
        "risk_penalty": 0.2,
        "confidence_shift": -4,
        "risk_tolerance_shift": -8,
    },
    "income": {
        "technical_weight": 0.25,
        "sentiment_weight": 0.15,
        "macro_weight": 0.42,
        "risk_penalty": 0.18,
        "confidence_shift": -2,
        "risk_tolerance_shift": -5,
    },
    "high conviction": {
        "technical_weight": 0.5,
        "sentiment_weight": 0.25,
        "macro_weight": 0.15,
        "risk_penalty": 0.1,
        "confidence_shift": 4,
        "risk_tolerance_shift": 7,
    },
}


def get_profile(symbol: str) -> dict[str, int]:
    upper = symbol.upper()
    if upper in PRICE_PROFILES:
        return PRICE_PROFILES[upper]

    seed = sum((index + 1) * ord(char) for index, char in enumerate(upper))
    return {
        "trend": 45 + (seed % 38),
        "momentum": 43 + ((seed // 3) % 42),
        "volatility": 30 + ((seed // 5) % 55),
        "sentiment": 42 + ((seed // 7) % 45),
        "macro": 45 + ((seed // 11) % 40),
    }


def get_company_profile(symbol: str) -> dict[str, str]:
    return COMPANY_PROFILES.get(
        symbol.upper(),
        {"company_name": symbol.upper(), "sector": "General equities", "market_style": "Unclassified"},
    )


def get_horizon_profile(horizon: str) -> dict[str, float | int | str]:
    return HORIZON_PROFILES.get(horizon.lower(), HORIZON_PROFILES["position"])


def get_objective_profile(objective: str) -> dict[str, float | int]:
    return OBJECTIVE_PROFILES.get(objective.lower(), OBJECTIVE_PROFILES["balanced growth"])


def technical_analysis_agent(symbol: str, horizon: str, profile: dict[str, int]) -> SignalCard:
    horizon_profile = get_horizon_profile(horizon)
    trend_weight = float(horizon_profile["trend_weight"])
    momentum_weight = float(horizon_profile["momentum_weight"])
    score = round((profile["trend"] * trend_weight) + (profile["momentum"] * momentum_weight))
    stance = "bullish" if score >= 72 else "neutral" if score >= 55 else "bearish"
    rationale = [
        f"Trend strength for {symbol.upper()} is modeled at {profile['trend']}/100.",
        f"Momentum for the selected {horizon} horizon is modeled at {profile['momentum']}/100.",
        f"The {horizon} horizon weights trend at {round(trend_weight * 100)}% and momentum at {round(momentum_weight * 100)}%.",
    ]
    if score >= 75:
        headline = "Trend and momentum are aligned."
        detail = f"{symbol.upper()} is acting constructively on price action for the selected {horizon} horizon."
    elif score >= 58:
        headline = "Trend is constructive, but not decisive."
        detail = f"{symbol.upper()} has enough technical support to stay on the watchlist, but not enough for an aggressive entry."
    else:
        headline = "Technical structure is still fragile."
        detail = f"{symbol.upper()} lacks enough trend confirmation to justify a confident setup on the current horizon."
    return SignalCard(agent="technical-analysis-agent", score=score, stance=stance, headline=headline, detail=detail, rationale=rationale)


def sentiment_analysis_agent(symbol: str, horizon: str, notes: str, profile: dict[str, int]) -> SignalCard:
    horizon_profile = get_horizon_profile(horizon)
    note_bias = 6 if "earnings" in notes.lower() or "product launch" in notes.lower() else 0
    horizon_bias = int(horizon_profile["sentiment_boost"])
    score = max(1, min(100, profile["sentiment"] + note_bias + horizon_bias))
    stance = "positive" if score >= 70 else "mixed" if score >= 50 else "negative"
    rationale = [
        f"Modeled sentiment score for {symbol.upper()} is {score}/100.",
        f"The {horizon} horizon applies a {horizon_bias:+d} narrative timing adjustment.",
        "Sentiment remains supporting evidence rather than a standalone trade trigger.",
    ]
    if score >= 72:
        headline = "Narrative support is helping the case."
        detail = f"News flow and market tone are supportive enough to reinforce the bullish side of {symbol.upper()}."
    elif score >= 55:
        headline = "Sentiment is supportive, but not a catalyst."
        detail = f"Market tone helps stabilize the thesis for {symbol.upper()}, but it is not strong enough to drive the decision on its own."
    else:
        headline = "Narrative support is weak."
        detail = f"Sentiment is not providing enough support to offset risk for {symbol.upper()}."
    return SignalCard(agent="sentiment-analysis-agent", score=score, stance=stance, headline=headline, detail=detail, rationale=rationale)


def macro_risk_agent(symbol: str, horizon: str, profile: dict[str, int]) -> SignalCard:
    horizon_profile = get_horizon_profile(horizon)
    macro_weight = float(horizon_profile["macro_weight"])
    volatility_weight = float(horizon_profile["volatility_weight"])
    risk_adjusted = max(1, round((profile["macro"] * macro_weight) + ((100 - profile["volatility"]) * volatility_weight)))
    stance = "supportive" if risk_adjusted >= 70 else "watchful" if risk_adjusted >= 50 else "fragile"
    rationale = [
        f"Macro and regime stability score for {symbol.upper()} is {risk_adjusted}/100.",
        f"Volatility estimate for the {horizon} horizon is {profile['volatility']}/100.",
        f"The {horizon} horizon weights macro regime at {round(macro_weight * 100)}% and volatility control at {round(volatility_weight * 100)}%.",
    ]
    if risk_adjusted >= 72:
        headline = "Macro conditions are supportive."
        detail = f"Broader regime conditions are not materially fighting the trade thesis for {symbol.upper()}."
    elif risk_adjusted >= 55:
        headline = "Macro backdrop needs respect."
        detail = f"{symbol.upper()} can work, but regime and volatility conditions still argue for measured sizing."
    else:
        headline = "Macro risk is the main brake."
        detail = f"Volatility and regime fit are the weakest parts of the setup for {symbol.upper()}."
    return SignalCard(agent="macro-risk-agent", score=risk_adjusted, stance=stance, headline=headline, detail=detail, rationale=rationale)


def portfolio_strategy_agent(objective: str, technical: SignalCard, sentiment: SignalCard, macro: SignalCard, profile: dict[str, int]) -> SignalCard:
    objective_profile = get_objective_profile(objective)
    technical_weight = float(objective_profile["technical_weight"])
    sentiment_weight = float(objective_profile["sentiment_weight"])
    macro_weight = float(objective_profile["macro_weight"])
    risk_penalty = float(objective_profile["risk_penalty"])
    risk_drag = (profile["volatility"] - 50) * risk_penalty
    combined = round((technical.score * technical_weight) + (sentiment.score * sentiment_weight) + (macro.score * macro_weight) - risk_drag)
    combined = max(1, min(100, combined))
    if combined >= 75:
        stance = "accumulate with risk controls"
    elif combined >= 58:
        stance = "watchlist or small starter position"
    else:
        stance = "avoid or wait"
    rationale = [
        f"Portfolio objective used for synthesis: {objective}.",
        f"The objective weights technical {round(technical_weight * 100)}%, sentiment {round(sentiment_weight * 100)}%, macro {round(macro_weight * 100)}%.",
        f"Volatility adjustment changed the strategy score by {round(-risk_drag)} points.",
    ]
    if combined >= 75:
        headline = "Fits as a controlled add."
        detail = f"For {objective}, the setup supports accumulation with explicit guardrails rather than full-size conviction."
    elif combined >= 58:
        headline = "Best treated as a starter or watchlist name."
        detail = f"For {objective}, this setup looks more suitable for patience and staged entry than immediate size."
    else:
        headline = "Not ready for allocation."
        detail = f"For {objective}, the current mix of signals is not strong enough to justify exposure."
    return SignalCard(agent="portfolio-strategy-agent", score=combined, stance=stance, headline=headline, detail=detail, rationale=rationale)


def supervisor_agent(
    symbol: str,
    horizon: str,
    objective: str,
    strategy: SignalCard,
    technical: SignalCard,
    sentiment: SignalCard,
    macro: SignalCard,
) -> tuple[str, int, str]:
    objective_profile = get_objective_profile(objective)
    confidence_shift = int(objective_profile["confidence_shift"])
    confidence = round((strategy.score * 0.5) + (technical.score * 0.2) + (sentiment.score * 0.1) + (macro.score * 0.2) + confidence_shift)
    confidence = max(1, min(100, confidence))
    if confidence >= 76:
        final_stance = "constructive bullish"
    elif confidence >= 60:
        final_stance = "cautious constructive"
    else:
        final_stance = "hold off"
    summary = (
        f"Supervisor agent rates {symbol.upper()} as {final_stance} with confidence {confidence}/100 "
        f"for a {horizon} horizon and {objective} objective after reconciling technical momentum, "
        "sentiment support, and macro-risk conditions."
    )
    return final_stance, confidence, summary


def build_agent_network() -> list[AgentNode]:
    return [
        AgentNode(
            agent_id="technical-analysis-agent",
            role="Technical market analyst",
            handoff_to=["supervisor-agent", "portfolio-strategy-agent"],
            objective="Evaluate trend, momentum, and setup quality.",
        ),
        AgentNode(
            agent_id="sentiment-analysis-agent",
            role="Market sentiment analyst",
            handoff_to=["supervisor-agent", "portfolio-strategy-agent"],
            objective="Evaluate headlines, earnings tone, and narrative strength.",
        ),
        AgentNode(
            agent_id="macro-risk-agent",
            role="Risk and regime analyst",
            handoff_to=["supervisor-agent", "portfolio-strategy-agent"],
            objective="Evaluate volatility, macro regime, and downside risk.",
        ),
        AgentNode(
            agent_id="portfolio-strategy-agent",
            role="Portfolio decision support",
            handoff_to=["supervisor-agent"],
            objective="Recommend position sizing logic and trade posture.",
        ),
        AgentNode(
            agent_id="supervisor-agent",
            role="Final orchestrator",
            handoff_to=["human-review"],
            objective="Reconcile specialist outputs and produce the final stance.",
        ),
    ]


def build_mcp_tools() -> list[MCPTool]:
    return [
        MCPTool(
            tool_name="marketdata.get_price_bars",
            server="market-data-mcp",
            description="Fetch OHLCV time series for technical indicators.",
            input_schema=["symbol", "interval", "lookback"],
            output_schema=["bars", "volume_profile"],
        ),
        MCPTool(
            tool_name="news.search_company",
            server="news-intelligence-mcp",
            description="Fetch recent headlines, press releases, and analyst commentary.",
            input_schema=["symbol", "date_range"],
            output_schema=["articles", "sentiment_signals"],
        ),
        MCPTool(
            tool_name="macro.get_regime_snapshot",
            server="macro-risk-mcp",
            description="Fetch rates, volatility, and sector regime context.",
            input_schema=["symbol", "horizon"],
            output_schema=["macro_score", "risk_flags"],
        ),
        MCPTool(
            tool_name="portfolio.run_risk_checks",
            server="portfolio-mcp",
            description="Evaluate position sizing, stop discipline, and exposure constraints.",
            input_schema=["symbol", "objective", "confidence"],
            output_schema=["allocation_hint", "guardrails"],
        ),
    ]


def build_google_stack() -> list[str]:
    return [
        "Cloud Run for serverless backend deployment",
        "Firebase Hosting for public frontend and custom domain",
        "Vertex AI Gemini as the production model path",
        "Google ADK as the production multi-agent orchestration path",
        "BigQuery for historical features and analytics",
        "Cloud Scheduler for market refresh jobs",
        "Cloud Logging and Cloud Monitoring for observability",
    ]


def build_guardrails(final_stance: str, horizon: str, objective: str, profile: dict[str, int]) -> list[RiskGuardrail]:
    tolerance_shift = int(get_horizon_profile(horizon)["risk_tolerance_shift"]) + int(get_objective_profile(objective)["risk_tolerance_shift"])
    adjusted_volatility = profile["volatility"] - tolerance_shift
    volatility_guidance = "Use smaller size or wait for confirmation." if adjusted_volatility >= 68 else "Normal starter size is acceptable."
    stance_guidance = "Require human approval before acting on aggressive entries." if final_stance != "hold off" else "Do not escalate beyond watchlist status."
    return [
        RiskGuardrail(name="Position Sizing", guidance=volatility_guidance),
        RiskGuardrail(name="Human Review", guidance=stance_guidance),
        RiskGuardrail(name="Risk Disclosure", guidance="This output is decision support, not investment advice."),
    ]


def derive_risk_level(profile: dict[str, int], confidence: int, horizon: str, objective: str) -> str:
    tolerance_shift = int(get_horizon_profile(horizon)["risk_tolerance_shift"]) + int(get_objective_profile(objective)["risk_tolerance_shift"])
    adjusted_volatility = profile["volatility"] - tolerance_shift
    if adjusted_volatility >= 80 or confidence < 55:
        return "Elevated"
    if adjusted_volatility >= 60 or confidence < 70:
        return "Moderate"
    return "Contained"


def derive_best_horizon(profile: dict[str, int]) -> str:
    if profile["volatility"] >= 75:
        return "Long-term"
    if profile["trend"] >= 75 and profile["momentum"] >= 70:
        return "Swing"
    return "Position"


def build_ticker_thesis(company: dict[str, str], symbol: str, final_stance: str, strongest_signal: str, weakest_signal: str) -> str:
    return (
        f"{company['company_name']} ({symbol.upper()}) screens as {final_stance}. "
        f"The setup is being helped most by {strongest_signal.lower()} and held back most by {weakest_signal.lower()}."
    )


def build_suggested_action(final_stance: str, objective: str, risk_level: str) -> str:
    if final_stance == "constructive bullish":
        return f"Use staged entries for {objective.lower()} with explicit stops and a {risk_level.lower()} risk budget."
    if final_stance == "cautious constructive":
        return f"Keep it on the watchlist or use a small starter position aligned to a {risk_level.lower()} risk budget."
    return "Stay patient, keep the name on watch, and wait for either stronger confirmation or lower risk."


def build_trend_series(symbol: str, horizon: str, profile: dict[str, int]) -> list[TrendPoint]:
    base_series = {
        "NVDA": [94, 98, 102, 108, 114, 121, 128, 134],
        "AAPL": [100, 101, 102, 103, 104, 106, 107, 109],
        "TSLA": [100, 96, 101, 94, 99, 92, 97, 95],
        "MSFT": [100, 101, 103, 104, 106, 108, 109, 111],
        "GOOGL": [100, 101, 103, 102, 104, 105, 107, 108],
        "COST": [100, 101, 103, 102, 104, 105, 106, 106],
        "AVGO": [100, 102, 101, 104, 106, 105, 107, 109],
        "RDW": [100, 97, 99, 95, 96, 98, 97, 99],
    }
    labels_by_horizon = {
        "swing": ["D-7", "D-6", "D-5", "D-4", "D-3", "D-2", "D-1", "Today"],
        "position": ["W-7", "W-6", "W-5", "W-4", "W-3", "W-2", "W-1", "Now"],
        "long-term": ["M-7", "M-6", "M-5", "M-4", "M-3", "M-2", "M-1", "Now"],
    }
    series = base_series.get(symbol.upper())
    if series is None:
        seed = sum((index + 1) * ord(char) for index, char in enumerate(symbol.upper()))
        slope = (profile["trend"] - 50) / 9
        momentum = (profile["momentum"] - 50) / 14
        volatility = max(1.0, profile["volatility"] / 28)
        value = 100.0
        series = []
        for index in range(8):
            wave = ((seed + index * 13) % 9) - 4
            value += slope + (momentum if index >= 4 else 0) + (wave * volatility * 0.18)
            series.append(round(value, 1))
        series[0] = 100.0
    labels = labels_by_horizon.get(horizon.lower(), labels_by_horizon["position"])
    return [TrendPoint(label=label, value=float(value)) for label, value in zip(labels, series)]


def build_recent_news(symbol: str, company: dict[str, str], profile: dict[str, int], notes: str) -> list[NewsItem]:
    upper = symbol.upper()
    company_name = company["company_name"]
    notes_lower = notes.lower()
    sentiment_tone = "supportive" if profile["sentiment"] >= 70 else "mixed" if profile["sentiment"] >= 55 else "soft"
    volatility_phrase = "elevated volatility" if profile["volatility"] >= 70 else "contained volatility"
    catalyst_phrase = "earnings timing is raising sensitivity" if "earnings" in notes_lower else "near-term catalyst visibility is limited"

    specific_news = {
        "NVDA": [
            NewsItem(
                headline="AI infrastructure demand remains the dominant narrative",
                tone="supportive",
                implication="Strong demand framing supports trend continuation, but expectations are already high.",
            ),
            NewsItem(
                headline="Channel checks still focus on accelerator supply and customer digestion",
                tone="mixed",
                implication="Execution remains strong, but any sign of slower order flow could compress momentum quickly.",
            ),
        ],
        "AAPL": [
            NewsItem(
                headline="Services resilience is helping offset hardware-cycle caution",
                tone="mixed",
                implication="Cash-flow stability supports the name, but upside usually needs a clearer product or upgrade catalyst.",
            ),
            NewsItem(
                headline="Investor focus remains on device refresh and platform monetization",
                tone="supportive",
                implication="The story is durable rather than explosive, which fits staged entries better than aggressive chasing.",
            ),
        ],
        "TSLA": [
            NewsItem(
                headline="Margin debate continues to dominate the narrative",
                tone="mixed",
                implication="The name can move fast in both directions because story strength and execution concerns are both active.",
            ),
            NewsItem(
                headline="Autonomy optimism still competes with delivery and pricing scrutiny",
                tone="mixed",
                implication="High conviction requires cleaner alignment between narrative and operating leverage.",
            ),
        ],
        "MSFT": [
            NewsItem(
                headline="Enterprise AI monetization continues to support the platform story",
                tone="supportive",
                implication="Narrative quality remains high, which helps the name hold up during market rotations.",
            ),
            NewsItem(
                headline="Cloud execution is still the anchor for investor confidence",
                tone="supportive",
                implication="Stable execution reduces downside asymmetry relative to higher-beta peers.",
            ),
        ],
        "GOOGL": [
            NewsItem(
                headline="Search durability and AI positioning both remain under review",
                tone="mixed",
                implication="The setup can work when narrative confidence improves, but re-rating depends on execution credibility.",
            ),
            NewsItem(
                headline="Advertising resilience is still a key support factor",
                tone="supportive",
                implication="Cash-flow strength helps keep downside more manageable than the headline debate suggests.",
            ),
        ],
        "COST": [
            NewsItem(
                headline="Membership renewal quality remains the core support factor",
                tone="supportive",
                implication="The defensive compounder profile helps Costco hold up better when market risk appetite weakens.",
            ),
            NewsItem(
                headline="Valuation discipline is the main constraint on aggressive entries",
                tone="mixed",
                implication="The business quality is strong, but the setup still needs patience when the stock already prices in execution.",
            ),
        ],
        "AVGO": [
            NewsItem(
                headline="Infrastructure and AI-exposure themes continue to support sentiment",
                tone="supportive",
                implication="The market still views the name as a durable compounder rather than a short-term trade only.",
            ),
            NewsItem(
                headline="Integration discipline and customer concentration stay in focus",
                tone="mixed",
                implication="Execution quality matters because expectations already assume strong operating leverage.",
            ),
        ],
        "RDW": [
            NewsItem(
                headline="Space infrastructure optionality keeps speculative interest alive",
                tone="mixed",
                implication="The upside case is thematic, but conviction depends on contract visibility and execution proof.",
            ),
            NewsItem(
                headline="Small-cap liquidity and program timing remain major swing factors",
                tone="soft",
                implication="Position sizing matters more here because narrative shifts can move the stock faster than fundamentals.",
            ),
        ],
    }

    base_items = specific_news.get(
        upper,
        [
            NewsItem(
                headline=f"{company_name} sentiment currently screens as {sentiment_tone}",
                tone=sentiment_tone,
                implication="Narrative support is helpful only when paired with confirming price action.",
            ),
            NewsItem(
                headline=f"Market is pricing {volatility_phrase} while {catalyst_phrase}",
                tone="watchful",
                implication="The setup is better handled with patient entries and explicit risk controls.",
            ),
        ],
    )

    contextual_item = NewsItem(
        headline=f"{company_name} setup notes: {catalyst_phrase}",
        tone="watchful" if "earnings" in notes_lower else sentiment_tone,
        implication="The supervisor treats this as a timing input rather than a standalone buy or sell trigger.",
    )
    return [*base_items, contextual_item]


def analyze_stock(payload: StockRequest) -> StockResponse:
    settings = get_settings()
    symbol = payload.symbol.upper()
    profile = get_profile(symbol)
    company = get_company_profile(symbol)

    technical = technical_analysis_agent(symbol, payload.horizon, profile)
    sentiment = sentiment_analysis_agent(symbol, payload.horizon, payload.notes, profile)
    macro = macro_risk_agent(symbol, payload.horizon, profile)
    strategy = portfolio_strategy_agent(payload.objective, technical, sentiment, macro, profile)
    final_stance, confidence, summary = supervisor_agent(
        symbol,
        payload.horizon,
        payload.objective,
        strategy,
        technical,
        sentiment,
        macro,
    )

    supervisor_summary = supervisor_summary_with_gemini(
        settings,
        symbol,
        {
            "technical_stance": technical.stance,
            "technical_score": technical.score,
            "sentiment_stance": sentiment.stance,
            "sentiment_score": sentiment.score,
            "macro_stance": macro.stance,
            "macro_score": macro.score,
            "strategy_stance": strategy.stance,
            "strategy_score": strategy.score,
            "final_stance": final_stance,
            "confidence": confidence,
            "objective": payload.objective,
            "horizon": payload.horizon,
        },
    )
    if supervisor_summary:
        summary = supervisor_summary

    strongest_card = max([technical, sentiment, macro, strategy], key=lambda card: card.score)
    weakest_card = min([technical, sentiment, macro, strategy], key=lambda card: card.score)
    risk_level = derive_risk_level(profile, confidence, payload.horizon, payload.objective)
    best_horizon = derive_best_horizon(profile)
    ticker_thesis = build_ticker_thesis(company, symbol, final_stance, strongest_card.agent, weakest_card.agent)
    suggested_action = build_suggested_action(final_stance, payload.objective, risk_level)
    trend_series = build_trend_series(symbol, payload.horizon, profile)
    recent_news = build_recent_news(symbol, company, profile, payload.notes)

    risks = [
        "Headline regime can reverse the signal rapidly.",
        "Volatility and macro conditions can dominate stock-specific strength.",
        "Low-confidence signals should remain in watchlist mode rather than execution mode.",
    ]

    steps = [
        AgentStep(
            name="Technical Analysis",
            agent="technical-analysis-agent",
            summary="Calculated trend and momentum score from market data features.",
            tool_calls=["marketdata.get_price_bars"],
        ),
        AgentStep(
            name="Sentiment Analysis",
            agent="sentiment-analysis-agent",
            summary="Synthesized headline and narrative support signals.",
            tool_calls=["news.search_company"],
        ),
        AgentStep(
            name="Macro Risk",
            agent="macro-risk-agent",
            summary="Assessed volatility and regime fit for the chosen horizon.",
            tool_calls=["macro.get_regime_snapshot"],
        ),
        AgentStep(
            name="Portfolio Strategy",
            agent="portfolio-strategy-agent",
            summary="Translated analysis into a trade posture and risk-aware sizing stance.",
            tool_calls=["portfolio.run_risk_checks"],
        ),
        AgentStep(
            name="Supervisor Review",
            agent="supervisor-agent",
            summary="Reconciled specialist outputs into the final decision-support summary and risk posture.",
            tool_calls=[],
        ),
    ]

    execution_notes = [
        "Technical scoring remains deterministic and auditable.",
        "Gemini is used only for supervisor synthesis in the deployed demo to reduce free-tier rate-limit pressure.",
        "If Gemini is unavailable, the workflow falls back to deterministic output without breaking the API.",
    ]

    return StockResponse(
        symbol=symbol,
        company_name=company["company_name"],
        sector=company["sector"],
        market_style=company["market_style"],
        title="Multi-Agent Stock Intelligence Report",
        final_stance=final_stance,
        confidence=confidence,
        risk_level=risk_level,
        best_horizon=best_horizon,
        executive_summary=summary,
        ticker_thesis=ticker_thesis,
        strongest_signal=strongest_card.headline,
        weakest_signal=weakest_card.headline,
        suggested_action=suggested_action,
        runtime_mode=settings.app_mode,
        model_provider=settings.gemini_model if settings.gemini_enabled else "deterministic-demo",
        signal_cards=[technical, sentiment, macro, strategy],
        trend_series=trend_series,
        recent_news=recent_news,
        risks=risks,
        guardrails=build_guardrails(final_stance, payload.horizon, payload.objective, profile),
        steps=steps,
        agent_network=build_agent_network(),
        mcp_tools=build_mcp_tools(),
        google_stack=build_google_stack(),
        execution_notes=execution_notes,
    )


app = FastAPI(title="GCP Stock Intelligence API", version="0.1.0")

settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins if settings.allowed_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "mode": settings.app_mode,
        "cloud": "gcp",
        "architecture": "a2a+mcp+google-stack",
        "gemini_enabled": "true" if settings.gemini_enabled else "false",
        "model": settings.gemini_model if settings.gemini_enabled else "deterministic-demo",
    }


@app.get("/api/agent-network", response_model=list[AgentNode])
def agent_network() -> list[AgentNode]:
    return build_agent_network()


@app.get("/api/mcp-tools", response_model=list[MCPTool])
def mcp_tools() -> list[MCPTool]:
    return build_mcp_tools()


@app.post("/api/analyze", response_model=StockResponse)
def analyze(payload: StockRequest) -> Any:
    return analyze_stock(payload)
