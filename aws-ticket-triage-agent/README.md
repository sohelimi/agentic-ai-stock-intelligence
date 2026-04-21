# AWS Ticket Triage Agent

`AWS Ticket Triage Agent` is an agentic AI support workflow app that:

- classifies incoming support tickets
- assigns severity
- recommends owner and response SLA
- drafts a reply
- generates an action checklist for the operations team
- shows explicit A2A handoffs and MCP-style tool usage

## Interview value

This project demonstrates:

- operational agent design
- agent-to-agent orchestration
- MCP-style enterprise tool contracts
- structured outputs for workflow automation
- serverless backend on AWS
- frontend deployment with GitHub-linked CI/CD

## Architecture

- Frontend: static HTML/CSS/JS
- Backend: AWS Lambda Function URL
- Optional future integrations: Zendesk, Jira, Slack, SES
- Default mode: `demo`
- A2A pattern: `classifier -> retrieval -> response -> workflow`
- MCP pattern: CRM, knowledge base, and observability tool contracts

## Run locally

You can open `frontend/index.html` directly in a browser.

To test the Lambda handler locally:

```bash
cd aws-ticket-triage-agent/backend
python3 -c "from app import lambda_handler; print(lambda_handler({'body':'{\"customer\":\"Acme\",\"issue\":\"API returns 500 for all requests\",\"impact\":\"checkout blocked\"}'}, None))"
```

## Deploy

- Backend: AWS Lambda
- Frontend: AWS Amplify Hosting
- Subdomain: `triage.deltatechus.com`

See [backend/aws-deploy.md](/Users/sohel/Documents/Python/AgenticAIClaude/aws-ticket-triage-agent/backend/aws-deploy.md).
