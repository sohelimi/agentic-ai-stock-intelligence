from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    problem: str = Field(..., min_length=10, max_length=2000)
    context: str = Field(default="", max_length=4000)
    outcome: str = Field(default="", max_length=1000)
    industry: str = Field(default="general", max_length=100)


class AgentStep(BaseModel):
    name: str
    summary: str
    agent: str
    tool_calls: list[str] = Field(default_factory=list)


class AgentCard(BaseModel):
    agent_id: str
    role: str
    objective: str
    inputs: list[str]
    outputs: list[str]


class MCPTool(BaseModel):
    tool_name: str
    description: str
    server: str
    input_schema: list[str]
    output_schema: list[str]


class IntegrationTarget(BaseModel):
    name: str
    kind: str
    purpose: str


class ResearchResponse(BaseModel):
    title: str
    clarified_goal: str
    plan: list[str]
    evidence: list[str]
    solution_outline: list[str]
    next_actions: list[str]
    steps: list[AgentStep]
    agent_network: list[AgentCard]
    mcp_tools: list[MCPTool]
    integration_targets: list[IntegrationTarget]


@dataclass(frozen=True)
class KnowledgeEntry:
    topic: str
    points: list[str]


KNOWLEDGE_PACK = [
    KnowledgeEntry(
        topic="cloud migration",
        points=[
            "Start with a thin slice that proves value before expanding scope.",
            "Separate stateless application services from data migration planning.",
            "Add cost guardrails and budget alerts before public launch.",
        ],
    ),
    KnowledgeEntry(
        topic="agentic ai delivery",
        points=[
            "Use explicit planning, tool selection, and reflection steps.",
            "Expose workflow stages to users instead of opaque model output.",
            "Keep a deterministic fallback path for demos and outages.",
        ],
    ),
    KnowledgeEntry(
        topic="operations",
        points=[
            "Define clear ownership, escalation paths, and success metrics.",
            "Ship a dashboard with visible status rather than only raw text output.",
            "Capture assumptions so stakeholders can correct them quickly.",
        ],
    ),
    KnowledgeEntry(
        topic="customer support",
        points=[
            "Classify urgency and business impact separately from sentiment.",
            "Route high-severity work through an explicit human approval step.",
            "Draft the response and the internal action plan as separate artifacts.",
        ],
    ),
]


def search_knowledge(problem: str, context: str, industry: str) -> list[str]:
    haystack = f"{problem} {context} {industry}".lower()
    evidence: list[str] = []
    for entry in KNOWLEDGE_PACK:
        if any(token in haystack for token in entry.topic.split()):
            evidence.extend(entry.points)
    if evidence:
        return evidence[:5]
    return [
        "Frame the problem in terms of user outcome, constraints, and available signals.",
        "Start with one measurable workflow before adding more tools or data sources.",
        "Design for observability, rollback, and low operating cost.",
    ]


def build_agent_network() -> list[AgentCard]:
    return [
        AgentCard(
            agent_id="intake-agent",
            role="Requirement analyst",
            objective="Normalize customer goals, constraints, and missing information.",
            inputs=["problem", "context", "outcome"],
            outputs=["structured brief", "assumptions"],
        ),
        AgentCard(
            agent_id="planner-agent",
            role="Solution planner",
            objective="Create the staged execution plan and success criteria.",
            inputs=["structured brief"],
            outputs=["delivery plan", "risk list"],
        ),
        AgentCard(
            agent_id="retrieval-agent",
            role="Knowledge retrieval",
            objective="Pull relevant evidence from approved tools and enterprise sources.",
            inputs=["structured brief", "industry"],
            outputs=["evidence set"],
        ),
        AgentCard(
            agent_id="synthesis-agent",
            role="Architect",
            objective="Combine the plan and evidence into a deployable solution recommendation.",
            inputs=["delivery plan", "evidence set"],
            outputs=["solution outline", "next actions"],
        ),
    ]


def build_mcp_tools() -> list[MCPTool]:
    return [
        MCPTool(
            tool_name="crm.lookup_account",
            description="Fetch account tier, open escalations, and renewal risk.",
            server="customer-system-mcp",
            input_schema=["account_name"],
            output_schema=["account_tier", "renewal_risk", "open_cases"],
        ),
        MCPTool(
            tool_name="kb.search_articles",
            description="Search the internal knowledge base for approved playbooks.",
            server="knowledge-base-mcp",
            input_schema=["query", "product_area"],
            output_schema=["articles", "confidence"],
        ),
        MCPTool(
            tool_name="jira.create_followup",
            description="Open implementation or incident tasks from agent output.",
            server="delivery-mcp",
            input_schema=["title", "priority", "owner_team"],
            output_schema=["ticket_id", "status"],
        ),
    ]


def build_integrations() -> list[IntegrationTarget]:
    return [
        IntegrationTarget(name="Salesforce", kind="CRM", purpose="Fetch customer context before planning."),
        IntegrationTarget(name="Confluence", kind="Knowledge Base", purpose="Retrieve approved delivery patterns."),
        IntegrationTarget(name="Jira", kind="Work Management", purpose="Create follow-up tickets from agent actions."),
    ]


def run_a2a_pipeline(problem: str, context: str, outcome: str, industry: str) -> ResearchResponse:
    normalized = " ".join(problem.strip().split())
    evidence = search_knowledge(problem, context, industry)

    assumptions = [
        "Customer wants a low-risk initial rollout.",
        "The first release should work with existing APIs rather than replace systems.",
        "Human review remains in place for customer-visible decisions.",
    ]

    plan = [
        "Clarify the business goal, user, and non-negotiable constraints.",
        "Model the workflow as cooperating agents with explicit handoffs.",
        "Connect retrieval and action tools through MCP-compatible interfaces.",
        "Deploy a low-cost pilot with observability, approval gates, and rollback.",
    ]

    solution_outline = [
        f"Primary objective: {outcome or 'deliver a usable solution with measurable business value'}",
        "A2A orchestration: intake-agent -> planner-agent -> retrieval-agent -> synthesis-agent.",
        "MCP integration layer: approved tool contracts for CRM, knowledge base, and ticketing systems.",
        "Runtime architecture: static frontend, FastAPI service, structured JSON outputs, audit-friendly workflow trace.",
        "Scalability path: replace demo agents with LLM-backed workers while preserving the orchestration contract.",
    ]

    next_actions = [
        "Finalize one customer workflow to automate end-to-end first.",
        "Define the first MCP server contract against an enterprise system.",
        "Add an approval checkpoint for high-risk or customer-visible outputs.",
        "Instrument latency, tool success rate, and acceptance rate in the pilot.",
    ]

    steps = [
        AgentStep(
            name="Intake",
            summary="Parsed the request into goals, constraints, and assumptions.",
            agent="intake-agent",
            tool_calls=["crm.lookup_account"],
        ),
        AgentStep(
            name="Planning",
            summary="Produced the staged delivery plan and evaluation criteria.",
            agent="planner-agent",
            tool_calls=[],
        ),
        AgentStep(
            name="Retrieval",
            summary="Queried approved knowledge sources through MCP-style tools.",
            agent="retrieval-agent",
            tool_calls=["kb.search_articles"],
        ),
        AgentStep(
            name="Synthesis",
            summary="Combined evidence and planning into a solution architecture.",
            agent="synthesis-agent",
            tool_calls=["jira.create_followup"],
        ),
    ]

    return ResearchResponse(
        title="A2A Research Brief",
        clarified_goal=f"Create a practical solution for: {normalized}",
        plan=plan,
        evidence=evidence,
        solution_outline=solution_outline,
        next_actions=next_actions + assumptions[:1],
        steps=steps,
        agent_network=build_agent_network(),
        mcp_tools=build_mcp_tools(),
        integration_targets=build_integrations(),
    )


app = FastAPI(title="GCP Research Studio API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "demo", "orchestration": "a2a+mcp"}


@app.get("/api/agent-network", response_model=list[AgentCard])
def agent_network() -> list[AgentCard]:
    return build_agent_network()


@app.get("/api/mcp-tools", response_model=list[MCPTool])
def mcp_tools() -> list[MCPTool]:
    return build_mcp_tools()


@app.post("/api/research", response_model=ResearchResponse)
def run_research(payload: ResearchRequest) -> Any:
    return run_a2a_pipeline(payload.problem, payload.context, payload.outcome, payload.industry)
