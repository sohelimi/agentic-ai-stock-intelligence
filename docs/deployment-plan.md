# Deployment Plan

## Project 1: GCP Research Studio

- Frontend hosting: Firebase Hosting
- Backend hosting: Cloud Run
- Domain: `research.deltatechus.com`
- Cost profile: usually near zero for low traffic

Why this stack:

- Firebase Hosting gives cheap static hosting, CDN, SSL, and custom domain support.
- Cloud Run is simple, scalable to zero, and easy to demo in research reviews.

## Project 2: AWS Ticket Triage Agent

- Frontend hosting: AWS Amplify Hosting
- Backend hosting: AWS Lambda Function URL
- Domain: `triage.deltatechus.com`
- Cost profile: usually near zero under free-tier or very low traffic

Why this stack:

- Amplify Hosting gives CI/CD from GitHub, SSL, and custom domain support.
- Lambda Function URL avoids API Gateway complexity and can stay cheap.

## Recommended sequence

1. Push this repo to GitHub.
2. Deploy `gcp-research-studio/backend` to Cloud Run.
3. Deploy `gcp-research-studio/frontend` to Firebase Hosting.
4. Connect `research.deltatechus.com`.
5. Deploy `aws-ticket-triage-agent/backend` to Lambda.
6. Deploy `aws-ticket-triage-agent/frontend` to Amplify.
7. Connect `triage.deltatechus.com`.

## Cost notes

- Keep logging retention minimal.
- Keep traffic low during demos.
- Use demo mode unless you explicitly add a paid LLM key.
- Add billing alerts on both clouds before enabling public access.
