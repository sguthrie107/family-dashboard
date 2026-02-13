#!/bin/bash
# Local development deployment script for Google Cloud Run

set -e

# Configuration
PROJECT_ID="your-gcp-project-id"
REGION="us-central1"
SERVICE_NAME="family-dashboard"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "🚀 Deploying Family Dashboard to Cloud Run"
echo "Project: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI is not installed"
    echo "Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    exit 1
fi

# Set the project
echo "📋 Setting GCP project..."
gcloud config set project ${PROJECT_ID}

# Build the Docker image
echo "🔨 Building Docker image..."
docker build -t ${IMAGE_NAME} .

# Push to Google Container Registry
echo "📤 Pushing image to GCR..."
docker push ${IMAGE_NAME}

# Deploy to Cloud Run
echo "🚢 Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_NAME} \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --max-instances 10 \
    --set-env-vars "ENVIRONMENT=production" \
    --set-env-vars "SECRET_KEY=${SECRET_KEY}"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🔒 To restrict access, run:"
echo "gcloud run services remove-iam-policy-binding ${SERVICE_NAME} \\"
echo "  --region=${REGION} \\"
echo "  --member=\"allUsers\" \\"
echo "  --role=\"roles/run.invoker\""
echo ""
echo "gcloud run services add-iam-policy-binding ${SERVICE_NAME} \\"
echo "  --region=${REGION} \\"
echo "  --member=\"user:your-email@domain.com\" \\"
echo "  --role=\"roles/run.invoker\""
