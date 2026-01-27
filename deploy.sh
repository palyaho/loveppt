#!/bin/bash

# LovePPT Cloud Run Deployment Script
# Usage: ./deploy.sh YOUR_PROJECT_ID

set -e

PROJECT_ID=${1:-$(gcloud config get-value project)}
REGION=${2:-asia-east1}
SERVICE_NAME="loveppt"
IMAGE="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "Deploying to project: ${PROJECT_ID}"
echo "Region: ${REGION}"

# Check if .env exists for env vars
if [ -f .env ]; then
    echo "Loading environment variables from .env"
    export $(grep -v '^#' .env | xargs)
fi

# Build and push image
echo "Building and pushing Docker image..."
gcloud builds submit --tag ${IMAGE} --project ${PROJECT_ID}

# Deploy to Cloud Run
echo "Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE} \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --memory 1Gi \
    --cpu 1 \
    --timeout 300 \
    --min-instances 0 \
    --max-instances 10 \
    --set-env-vars "OPENAI_API_KEY=${OPENAI_API_KEY},OPENAI_BASE_URL=${OPENAI_BASE_URL:-https://api.openai.com/v1},GOOGLE_API_KEY=${GOOGLE_API_KEY},JWT_SECRET=${JWT_SECRET:-$(openssl rand -hex 32)}" \
    --project ${PROJECT_ID}

# Get the service URL
SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} --platform managed --region ${REGION} --format 'value(status.url)' --project ${PROJECT_ID})

echo ""
echo "Deployment complete!"
echo "Service URL: ${SERVICE_URL}"
