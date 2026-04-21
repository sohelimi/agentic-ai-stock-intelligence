# AWS Deployment

## Backend

Package `app.py` as a Lambda function using Python 3.12.

Recommended settings:

- memory: 256 MB
- timeout: 15 seconds
- auth type for Function URL: `NONE` for demo, or `AWS_IAM` later
- CORS: allow the Amplify frontend domain

## Frontend

Deploy the `frontend` folder with AWS Amplify Hosting connected to GitHub.

Set the frontend API constant in `frontend/app.js` to your Lambda Function URL.

## Custom domain

Connect `triage.deltatechus.com` in Amplify Hosting after the site is live.

If your DNS is outside Route 53, Amplify will give you the CNAME record to add.

