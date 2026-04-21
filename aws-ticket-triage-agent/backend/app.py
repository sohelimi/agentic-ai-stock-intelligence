from __future__ import annotations

import json
from typing import Any


def detect_severity(issue: str, impact: str) -> str:
    text = f"{issue} {impact}".lower()
    if any(term in text for term in ["outage", "down", "500", "payment", "checkout blocked"]):
        return "critical"
    if any(term in text for term in ["slow", "degraded", "cannot login", "integration failed"]):
        return "high"
    if any(term in text for term in ["question", "clarification", "feature request"]):
        return "low"
    return "medium"


def recommend_owner(issue: str) -> str:
    text = issue.lower()
    if any(term in text for term in ["api", "webhook", "integration", "500"]):
        return "backend engineering"
    if any(term in text for term in ["ui", "page", "frontend", "layout"]):
        return "frontend engineering"
    if any(term in text for term in ["billing", "invoice", "payment"]):
        return "billing operations"
    return "support operations"


def classify_ticket_agent(issue: str, impact: str) -> dict[str, str]:
    severity = detect_severity(issue, impact)
    owner = recommend_owner(issue)
    return {
        "severity": severity,
        "owner": owner,
        "business_risk": "revenue" if severity == "critical" else "service quality",
    }


def retrieval_agent(issue: str) -> dict[str, Any]:
    lowered = issue.lower()
    if "500" in lowered or "api" in lowered:
        playbook = "API incident playbook"
        tools = ["kb.search_articles", "observability.lookup_errors"]
    elif "billing" in lowered or "invoice" in lowered:
        playbook = "Billing dispute workflow"
        tools = ["crm.lookup_account", "billing.fetch_invoice_status"]
    else:
        playbook = "General support triage playbook"
        tools = ["kb.search_articles"]
    return {"playbook": playbook, "tools": tools}


def response_agent(customer: str, issue: str, classification: dict[str, str]) -> dict[str, str]:
    severity = classification["severity"]
    owner = classification["owner"]
    sla = {
        "critical": "15 minutes",
        "high": "1 hour",
        "medium": "4 business hours",
        "low": "1 business day",
    }[severity]
    draft_reply = (
        f"Hi {customer}, we have reviewed your report regarding '{issue}'. "
        f"We classified it as {severity} and routed it to {owner}. "
        f"Our target next update window is {sla}. "
        "We will share progress again after confirming scope and mitigation steps."
    )
    return {"response_sla": sla, "draft_reply": draft_reply}


def workflow_agent(owner: str, severity: str) -> list[str]:
    checklist = [
        "Confirm whether the issue is reproducible and still active.",
        f"Assign the ticket to {owner}.",
        "Collect logs, timestamps, account identifiers, and environment details.",
        "Update the customer with current status and next checkpoint.",
    ]
    if severity == "critical":
        checklist.insert(0, "Trigger incident process and notify the on-call owner immediately.")
    return checklist


def build_agent_network() -> list[dict[str, Any]]:
    return [
        {
            "agent_id": "ticket-classifier",
            "role": "Issue classifier",
            "handoff_to": "retrieval-agent",
            "responsibility": "Assess severity, ownership, and risk.",
        },
        {
            "agent_id": "retrieval-agent",
            "role": "Context retriever",
            "handoff_to": "response-agent",
            "responsibility": "Fetch playbooks and customer context via MCP tools.",
        },
        {
            "agent_id": "response-agent",
            "role": "Customer communications",
            "handoff_to": "workflow-agent",
            "responsibility": "Draft the external response and SLA update.",
        },
        {
            "agent_id": "workflow-agent",
            "role": "Ops coordinator",
            "handoff_to": "human-review",
            "responsibility": "Generate internal next steps and escalation actions.",
        },
    ]


def build_mcp_tools() -> list[dict[str, Any]]:
    return [
        {
            "tool_name": "crm.lookup_account",
            "server": "customer-system-mcp",
            "purpose": "Fetch tier, SLA contract, and account risk.",
        },
        {
            "tool_name": "kb.search_articles",
            "server": "knowledge-base-mcp",
            "purpose": "Retrieve approved support playbooks.",
        },
        {
            "tool_name": "observability.lookup_errors",
            "server": "ops-mcp",
            "purpose": "Check incident signals and current service impact.",
        },
    ]


def build_response(customer: str, issue: str, impact: str) -> dict[str, Any]:
    classification = classify_ticket_agent(issue, impact)
    retrieval = retrieval_agent(issue)
    response_payload = response_agent(customer, issue, classification)
    checklist = workflow_agent(classification["owner"], classification["severity"])

    steps = [
        {
            "name": "Classification",
            "agent": "ticket-classifier",
            "summary": f"Assigned severity {classification['severity']} and owner {classification['owner']}.",
            "tool_calls": [],
        },
        {
            "name": "Retrieval",
            "agent": "retrieval-agent",
            "summary": f"Selected {retrieval['playbook']}.",
            "tool_calls": retrieval["tools"],
        },
        {
            "name": "Response",
            "agent": "response-agent",
            "summary": "Drafted the customer update and SLA commitment.",
            "tool_calls": [],
        },
        {
            "name": "Workflow",
            "agent": "workflow-agent",
            "summary": "Prepared the internal operations checklist and escalation path.",
            "tool_calls": ["ticketing.create_followup"],
        },
    ]

    return {
        "severity": classification["severity"],
        "recommended_owner": classification["owner"],
        "response_sla": response_payload["response_sla"],
        "draft_reply": response_payload["draft_reply"],
        "ops_checklist": checklist,
        "selected_playbook": retrieval["playbook"],
        "agent_network": build_agent_network(),
        "mcp_tools": build_mcp_tools(),
        "steps": steps,
    }


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Allow-Methods": "OPTIONS,POST,GET",
        },
        "body": json.dumps(body),
    }


def lambda_handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    method = event.get("requestContext", {}).get("http", {}).get("method")

    if method == "OPTIONS":
        return _response(200, {"ok": True})

    if method == "GET":
        return _response(
            200,
            {
                "status": "ok",
                "orchestration": "a2a+mcp",
                "agent_network": build_agent_network(),
                "mcp_tools": build_mcp_tools(),
            },
        )

    body = event.get("body") or "{}"
    payload = json.loads(body)

    customer = payload.get("customer", "Customer")
    issue = payload.get("issue", "").strip()
    impact = payload.get("impact", "").strip()

    if len(issue) < 8:
        return _response(400, {"error": "Issue must be at least 8 characters long."})

    return _response(200, build_response(customer, issue, impact))
