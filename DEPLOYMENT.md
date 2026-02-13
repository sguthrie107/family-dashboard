# Deployment Guide

## Quick Start - Local Development

1. **Install retirement-calculator as dependency:**
   ```bash
   cd ../retirement-calculator
   pip install -e .
   cd ../family-dashboard
   ```

2. **Install dashboard dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Run locally:**
   ```bash
   uvicorn app.main:app --reload --port 8080
   ```

5. **Access at:** http://localhost:8080

## Google Cloud Run Deployment

### Prerequisites

- Google Cloud account with billing enabled
- gcloud CLI installed: https://cloud.google.com/sdk/docs/install
- Docker installed locally
- Project with Cloud Run API enabled

### Setup

1. **Authenticate with Google Cloud:**
   ```bash
   gcloud auth login
   gcloud auth configure-docker
   ```

2. **Set your project:**
   ```bash
   gcloud config set project YOUR_PROJECT_ID
   ```

3. **Generate a secure secret key:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

### Deploy

#### Option 1: Manual Deployment

```bash
# Set variables
PROJECT_ID="your-project-id"
REGION="us-central1"
SERVICE_NAME="family-dashboard"

# Build image
docker build -t gcr.io/${PROJECT_ID}/${SERVICE_NAME} .

# Push to GCR
docker push gcr.io/${PROJECT_ID}/${SERVICE_NAME}

# Deploy to Cloud Run
gcloud run deploy ${SERVICE_NAME} \
  --image gcr.io/${PROJECT_ID}/${SERVICE_NAME} \
  --platform managed \
  --region ${REGION} \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10 \
  --set-env-vars "ENVIRONMENT=production,SECRET_KEY=your-secret-key"
```

#### Option 2: Using deploy.sh Script

```bash
# Edit deploy.sh with your project ID
nano deploy.sh

# Make executable
chmod +x deploy.sh

# Set secret key environment variable
export SECRET_KEY="your-secret-key-here"

# Run deployment
./deploy.sh
```

### Security Configuration

#### Restrict Access to Specific Users

After initial deployment, remove public access:

```bash
# Remove public access
gcloud run services remove-iam-policy-binding family-dashboard \
  --region=us-central1 \
  --member="allUsers" \
  --role="roles/run.invoker"

# Add specific users
gcloud run services add-iam-policy-binding family-dashboard \
  --region=us-central1 \
  --member="user:alyssa@yourdomain.com" \
  --role="roles/run.invoker"

gcloud run services add-iam-policy-binding family-dashboard \
  --region=us-central1 \
  --member="user:steven@yourdomain.com" \
  --role="roles/run.invoker"
```

#### Using Secret Manager (Recommended for Production)

```bash
# Create secret
echo -n "your-secret-key" | gcloud secrets create dashboard-secret-key --data-file=-

# Grant Cloud Run access
gcloud secrets add-iam-policy-binding dashboard-secret-key \
  --member="serviceAccount:YOUR_PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Deploy with secret
gcloud run deploy family-dashboard \
  --image gcr.io/${PROJECT_ID}/family-dashboard \
  --platform managed \
  --region us-central1 \
  --set-secrets="SECRET_KEY=dashboard-secret-key:latest"
```

### Monitoring

#### View Logs

```bash
gcloud run services logs read family-dashboard \
  --region=us-central1 \
  --limit=50
```

#### View Service Details

```bash
gcloud run services describe family-dashboard \
  --region=us-central1
```

#### Health Check

```bash
# Get service URL
SERVICE_URL=$(gcloud run services describe family-dashboard \
  --region=us-central1 \
  --format='value(status.url)')

# Check health
curl ${SERVICE_URL}/health
```

### Updating

To update the deployed service:

```bash
# Rebuild and push
docker build -t gcr.io/${PROJECT_ID}/family-dashboard .
docker push gcr.io/${PROJECT_ID}/family-dashboard

# Deploy new version
gcloud run deploy family-dashboard \
  --image gcr.io/${PROJECT_ID}/family-dashboard \
  --platform managed \
  --region us-central1
```

### Cost Optimization

Cloud Run bills per request and compute time:

- **Free tier**: 2 million requests/month, 360,000 GB-seconds/month
- **Typical family use**: ~$0-5/month with occasional access
- **Set budget alerts** in GCP Console under Billing

### Troubleshooting

#### Container fails to start

Check logs:
```bash
gcloud run services logs read family-dashboard --region=us-central1
```

Common issues:
- Missing environment variables
- Port mismatch (ensure app runs on 8080)
- Missing dependencies in requirements.txt

#### Can't access service

Check IAM permissions:
```bash
gcloud run services get-iam-policy family-dashboard --region=us-central1
```

#### Import errors

Ensure retirement-calculator is properly copied in Dockerfile and installed as editable package.

### Rollback

If deployment fails, rollback to previous version:

```bash
# List revisions
gcloud run revisions list --service=family-dashboard --region=us-central1

# Rollback to specific revision
gcloud run services update-traffic family-dashboard \
  --to-revisions=family-dashboard-00001-abc=100 \
  --region=us-central1
```

## Alternative Hosting Options

### Local Network Server

Run on home server for family LAN access:

```bash
# Run with specific host binding
uvicorn app.main:app --host 0.0.0.0 --port 8080

# Access from other devices: http://SERVER_IP:8080
```

### VPS (e.g., DigitalOcean, Linode)

Similar to Cloud Run but with full VM control:

```bash
# On VPS
git clone YOUR_REPO
cd family-dashboard
pip install -r requirements.txt
pip install -e ../retirement-calculator

# Use systemd or supervisor to run as service
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Configure reverse proxy (nginx) for HTTPS:
```nginx
server {
    listen 80;
    server_name dashboard.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Security Checklist

- [ ] Change default SECRET_KEY in production
- [ ] Restrict Cloud Run access via IAM
- [ ] Use HTTPS (automatic with Cloud Run)
- [ ] Enable Cloud Armor for DDoS protection (if needed)
- [ ] Set up budget alerts
- [ ] Review logs regularly
- [ ] Keep dependencies updated
- [ ] Use Secret Manager for sensitive data
- [ ] Enable audit logging
- [ ] Test disaster recovery
