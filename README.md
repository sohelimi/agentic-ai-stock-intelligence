# Agentic AI Interview Projects

This repository contains two low-cost, open-source, interview-ready agentic AI projects:

1. `gcp-research-studio`
   A multi-step research and solution-design agent deployed on GCP.
2. `aws-ticket-triage-agent`
   A support triage and response-planning agent deployed on AWS.
3. `gcp-stock-intelligence`
   A GCP-first multi-agent stock intelligence and signal synthesis platform.

Both projects are designed to:

- run in a no-cost or minimal-cost hosting model
- work in `demo` mode without paid model APIs
- support optional real LLM integration later
- expose a graphical web interface under a custom subdomain such as `https://research.deltatechus.com` or `https://triage.deltatechus.com`

## Why these two projects

They give you two distinct interview stories:

- a planning and research agent with retrieval and solution synthesis
- an operations workflow agent that classifies, routes, and drafts responses
- a finance-oriented multi-agent decision-support system with technical, sentiment, macro, and portfolio agents

That combination shows agent design, backend APIs, UI, deployment, cloud knowledge, cost control, and open-source hygiene.
The current version also includes explicit A2A orchestration and MCP-style tool contracts so it lines up better with Agentic AI job requirements.

## Suggested subdomains

- GCP: `research.deltatechus.com`
- AWS: `triage.deltatechus.com`
- GCP Stock App: `markets.deltatechus.com`

## Repository layout

```text
gcp-research-studio/
aws-ticket-triage-agent/
gcp-stock-intelligence/
docs/
```

## Next steps

1. Create a Git repository here.
2. Deploy the GCP app to Cloud Run plus Firebase Hosting.
3. Deploy the AWS app to Lambda plus Amplify Hosting.
4. Point your `deltatechus.com` DNS records to the generated targets.

See [docs/deployment-plan.md](/Users/sohel/Documents/Python/AgenticAIClaude/docs/deployment-plan.md) for the exact deployment path.
See [docs/custom-domains.md](/Users/sohel/Documents/Python/AgenticAIClaude/docs/custom-domains.md) for the subdomain mapping plan.
See [docs/job-fit-matrix.md](/Users/sohel/Documents/Python/AgenticAIClaude/docs/job-fit-matrix.md) for how the repository maps to the job description.
