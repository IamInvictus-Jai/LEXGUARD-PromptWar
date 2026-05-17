# LexGuard Backend — Deployment Guide

## 🚀 Deployment Options

### Option 1: Local Development (Already Covered)
See `QUICKSTART.md` for local setup.

---

## Option 2: Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.11-slim

# Install system dependencies for PDF/OCR processing
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY LexGuard-SKILL.md .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  lexguard-backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - GEMINI_MODEL=gemini-2.0-flash-exp
      - DEBUG=False
      - LOG_LEVEL=INFO
      - MAX_FILE_SIZE_MB=50
      - ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
```

### Build and Run

```bash
# Build the image
docker build -t lexguard-backend .

# Run with docker-compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## Option 3: Cloud Deployment

### Google Cloud Run (Recommended for Gemini)

#### 1. Create Dockerfile (same as above)

#### 2. Build and push to Google Container Registry

```bash
# Set project ID
export PROJECT_ID=your-gcp-project-id

# Build and tag
docker build -t gcr.io/$PROJECT_ID/lexguard-backend .

# Push to GCR
docker push gcr.io/$PROJECT_ID/lexguard-backend
```

#### 3. Deploy to Cloud Run

```bash
gcloud run deploy lexguard-backend \
  --image gcr.io/$PROJECT_ID/lexguard-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY \
  --set-env-vars GEMINI_MODEL=gemini-2.0-flash-exp \
  --set-env-vars DEBUG=False \
  --memory 2Gi \
  --timeout 300 \
  --max-instances 10
```

#### 4. Get the service URL

```bash
gcloud run services describe lexguard-backend \
  --platform managed \
  --region us-central1 \
  --format 'value(status.url)'
```

---

### AWS Elastic Container Service (ECS)

#### 1. Create ECR repository

```bash
aws ecr create-repository --repository-name lexguard-backend
```

#### 2. Build and push

```bash
# Get ECR login
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t lexguard-backend .
docker tag lexguard-backend:latest \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com/lexguard-backend:latest

# Push
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/lexguard-backend:latest
```

#### 3. Create ECS task definition

```json
{
  "family": "lexguard-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "lexguard-backend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/lexguard-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "GEMINI_API_KEY",
          "value": "your-api-key"
        },
        {
          "name": "DEBUG",
          "value": "False"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/lexguard-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### 4. Create ECS service with Application Load Balancer

---

### Azure Container Instances

```bash
# Create resource group
az group create --name lexguard-rg --location eastus

# Create container instance
az container create \
  --resource-group lexguard-rg \
  --name lexguard-backend \
  --image <your-registry>/lexguard-backend:latest \
  --cpu 2 \
  --memory 4 \
  --ports 8000 \
  --environment-variables \
    GEMINI_API_KEY=$GEMINI_API_KEY \
    DEBUG=False \
  --dns-name-label lexguard-backend

# Get the FQDN
az container show \
  --resource-group lexguard-rg \
  --name lexguard-backend \
  --query ipAddress.fqdn
```

---

## Option 4: Platform-as-a-Service

### Heroku

#### 1. Create Procfile

```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

#### 2. Create runtime.txt

```
python-3.11.0
```

#### 3. Deploy

```bash
# Login to Heroku
heroku login

# Create app
heroku create lexguard-backend

# Set environment variables
heroku config:set GEMINI_API_KEY=your-api-key
heroku config:set GEMINI_MODEL=gemini-2.0-flash-exp

# Deploy
git push heroku main

# Open
heroku open
```

---

### Railway

#### 1. Create railway.json

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

#### 2. Deploy

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Set environment variables
railway variables set GEMINI_API_KEY=your-api-key

# Deploy
railway up
```

---

### Render

#### 1. Create render.yaml

```yaml
services:
  - type: web
    name: lexguard-backend
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: GEMINI_API_KEY
        sync: false
      - key: GEMINI_MODEL
        value: gemini-2.0-flash-exp
      - key: DEBUG
        value: False
```

#### 2. Deploy via Render Dashboard or CLI

---

## 🔒 Security Considerations

### Environment Variables
- **Never commit `.env` to git**
- Use secrets management:
  - GCP: Secret Manager
  - AWS: Secrets Manager or Parameter Store
  - Azure: Key Vault
  - Heroku: Config Vars

### API Key Protection
```python
# In production, use secrets manager
from google.cloud import secretmanager

def get_secret(secret_id):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")

# Update config.py
GEMINI_API_KEY = get_secret("gemini-api-key")
```

### CORS Configuration
```python
# In production, set specific origins
ALLOWED_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
```

### Rate Limiting
```python
# Add to requirements.txt
slowapi==0.1.9

# Add to main.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add to routes
@router.post("/analyze")
@limiter.limit("10/minute")
async def analyze_contract(request: Request, file: UploadFile = File(...)):
    ...
```

---

## 📊 Monitoring & Logging

### Structured Logging to Cloud

#### Google Cloud Logging
```python
# Add to requirements.txt
google-cloud-logging==3.5.0

# Update logging.py
from google.cloud import logging as cloud_logging

if not settings.DEBUG:
    client = cloud_logging.Client()
    client.setup_logging()
```

#### AWS CloudWatch
```python
# Add to requirements.txt
watchtower==3.0.1

# Update logging.py
import watchtower

if not settings.DEBUG:
    handler = watchtower.CloudWatchLogHandler()
    logging.getLogger().addHandler(handler)
```

### Health Checks
```python
# Add detailed health check
@app.get("/api/health/detailed")
async def detailed_health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "model": settings.GEMINI_MODEL,
        "checks": {
            "gemini_api": await check_gemini_connection(),
            "disk_space": check_disk_space(),
            "memory": check_memory_usage()
        }
    }
```

---

## 🔧 Performance Optimization

### Caching with Redis

```python
# Add to requirements.txt
redis==5.0.0
aioredis==2.0.1

# Create cache service
import hashlib
import json
from redis import asyncio as aioredis

class CacheService:
    def __init__(self):
        self.redis = aioredis.from_url(settings.REDIS_URL)
    
    async def get_cached_report(self, file_hash: str):
        cached = await self.redis.get(f"report:{file_hash}")
        return json.loads(cached) if cached else None
    
    async def cache_report(self, file_hash: str, report: dict):
        await self.redis.setex(
            f"report:{file_hash}",
            3600,  # 1 hour TTL
            json.dumps(report)
        )
    
    def hash_file(self, content: bytes) -> str:
        return hashlib.sha256(content).hexdigest()
```

### Background Tasks with Celery

```python
# Add to requirements.txt
celery==5.3.0
redis==5.0.0

# Create celery_app.py
from celery import Celery

celery_app = Celery(
    "lexguard",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task
def analyze_contract_task(file_content: bytes, filename: str):
    # Run analysis in background
    pipeline = AnalysisPipeline()
    return pipeline.analyze_document(file_content, filename)
```

---

## 📈 Scaling Considerations

### Horizontal Scaling
- Stateless design allows easy horizontal scaling
- Use load balancer (ALB, Cloud Load Balancer)
- Auto-scaling based on CPU/memory/request count

### Vertical Scaling
- Increase memory for larger documents
- Increase CPU for faster processing
- Recommended: 2GB RAM, 1 vCPU minimum

### Database (Future)
- Add PostgreSQL for user management
- Add MongoDB for document storage
- Add Redis for caching and rate limiting

---

## 🧪 Testing in Production

### Smoke Tests
```bash
# Health check
curl https://your-domain.com/api/health

# Analyze test document
curl -X POST https://your-domain.com/api/v1/analyze \
  -F "file=@test_contract.pdf"
```

### Load Testing
```bash
# Install Apache Bench
apt-get install apache2-utils

# Run load test
ab -n 100 -c 10 -p test_contract.pdf \
  -T multipart/form-data \
  https://your-domain.com/api/v1/analyze
```

---

## 📝 Deployment Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Configure `ALLOWED_ORIGINS` with actual frontend URLs
- [ ] Use secrets manager for `GEMINI_API_KEY`
- [ ] Set up structured logging to cloud provider
- [ ] Configure health checks
- [ ] Set up monitoring and alerts
- [ ] Configure auto-scaling
- [ ] Set up rate limiting
- [ ] Configure HTTPS/SSL
- [ ] Set up CDN for static assets (if any)
- [ ] Configure backup strategy
- [ ] Set up CI/CD pipeline
- [ ] Document API endpoints
- [ ] Set up error tracking (Sentry, Rollbar)
- [ ] Configure log retention policies

---

## 🎯 Recommended Production Stack

```
Frontend: React/Vue on Vercel/Netlify
Backend: FastAPI on Google Cloud Run
Caching: Redis on Cloud Memorystore
Monitoring: Google Cloud Logging + Monitoring
Secrets: Google Secret Manager
CDN: Cloudflare
Domain: Custom domain with SSL
```

---

## 📞 Support

For deployment issues:
1. Check logs: `docker logs <container-id>` or cloud provider logs
2. Verify environment variables are set correctly
3. Ensure Gemini API key has sufficient quota
4. Check network connectivity to Gemini API
5. Verify file upload size limits

---

**Ready to deploy! Choose your platform and follow the guide above.**
