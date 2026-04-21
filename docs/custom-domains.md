# Custom Domains Under `deltatechus.com`

## GCP app

- Suggested hostname: `research.deltatechus.com`
- Frontend target: Firebase Hosting custom domain
- Backend target: keep on the default Cloud Run URL to avoid extra load balancer cost

## AWS app

- Suggested hostname: `triage.deltatechus.com`
- Frontend target: Amplify Hosting custom domain
- Backend target: keep on the default Lambda Function URL

## DNS strategy

Use each cloud provider for the public web app only:

- `research.deltatechus.com` -> Firebase Hosting
- `triage.deltatechus.com` -> Amplify Hosting

That avoids paying extra for API-specific custom domain routing unless you need it later.

## CORS

Once both frontends are live:

- restrict the GCP API `allow_origins` to `https://research.deltatechus.com`
- restrict the AWS Lambda URL CORS to `https://triage.deltatechus.com`

