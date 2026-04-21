# Cloud Run Deployment

## Deploy backend

```bash
gcloud run deploy gcp-stock-intelligence-api \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 2
```

## Suggested environment variables

- `APP_MODE=demo` or `APP_MODE=gemini`
- `GEMINI_API_KEY=...`
- `GEMINI_MODEL=gemini-2.5-flash`
- `ALLOWED_ORIGINS=https://markets.deltatechus.com`

## Suggested frontend hosting

Use Firebase Hosting for the public UI and keep the API on its default Cloud Run URL to minimize cost.
