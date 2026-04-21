# Cloud Run Deployment

## Deploy backend

```bash
gcloud run deploy gcp-research-studio-api \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 2
```

## Environment variables

- `APP_MODE=demo`
- `ALLOWED_ORIGINS=*`

## Custom domain

Use the Cloud Run service as the API backend only.

Recommended public URL strategy:

- frontend on Firebase Hosting
- frontend calls the Cloud Run API URL directly

If you want a backend custom domain later, put a load balancer in front of Cloud Run, but that usually increases cost.

