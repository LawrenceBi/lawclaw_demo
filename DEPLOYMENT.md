# Deployment Guide

## 🚀 Deployed to GitHub

**Repository**: https://github.com/LawrenceBi/lawclaw_demo

The AI_CODING_RATE OData Service has been successfully pushed to GitHub and is ready for deployment.

## 📦 What's Included

All code, tests, and documentation have been committed:
- ✅ Flask OData service implementation
- ✅ Comprehensive TDD test suite (25+ tests)
- ✅ Docker deployment configuration
- ✅ Complete documentation
- ✅ Setup scripts

## 🔧 Quick Deployment Options

### Option 1: Clone and Run Locally

```bash
# Clone the repository
git clone https://github.com/LawrenceBi/lawclaw_demo.git
cd lawclaw_demo

# Setup
./setup.sh

# Configure
cp .env.example .env
# Edit .env with your HANA credentials

# Run tests
pytest

# Start service
python app/service.py
```

### Option 2: Docker Deployment

```bash
# Clone the repository
git clone https://github.com/LawrenceBi/lawclaw_demo.git
cd lawclaw_demo

# Configure
cp .env.example .env
# Edit .env with your HANA credentials

# Build and run
docker-compose up --build
```

### Option 3: Cloud Deployment (SAP BTP)

#### Using Cloud Foundry

1. Install CF CLI
2. Configure `manifest.yml`:

```yaml
applications:
- name: ai-coding-service
  memory: 512M
  instances: 1
  buildpack: python_buildpack
  command: gunicorn -w 4 -b 0.0.0.0:$PORT app.service:app
  env:
    FLASK_ENV: production
```

3. Deploy:
```bash
cf push
```

#### Using Kubernetes

1. Build Docker image:
```bash
docker build -t your-registry/ai-coding-service:v1.0 .
docker push your-registry/ai-coding-service:v1.0
```

2. Create Kubernetes deployment:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-coding-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-coding-service
  template:
    metadata:
      labels:
        app: ai-coding-service
    spec:
      containers:
      - name: ai-coding-service
        image: your-registry/ai-coding-service:v1.0
        ports:
        - containerPort: 5000
        envFrom:
        - secretRef:
            name: hana-credentials
---
apiVersion: v1
kind: Service
metadata:
  name: ai-coding-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 5000
  selector:
    app: ai-coding-service
```

3. Apply:
```bash
kubectl apply -f deployment.yaml
```

## 🔐 Security Configuration

### Environment Variables (Production)

Never commit `.env` file. Use secure secrets management:

**Cloud Foundry:**
```bash
cf set-env ai-coding-service HANA_HOST your-host.hana.ondemand.com
cf set-env ai-coding-service HANA_USER your-user
cf set-env ai-coding-service HANA_PASSWORD your-password
```

**Kubernetes:**
```bash
kubectl create secret generic hana-credentials \
  --from-literal=HANA_HOST=your-host.hana.ondemand.com \
  --from-literal=HANA_USER=your-user \
  --from-literal=HANA_PASSWORD=your-password
```

**Docker:**
```bash
docker run -d \
  -e HANA_HOST=your-host \
  -e HANA_USER=your-user \
  -e HANA_PASSWORD=your-password \
  -p 5000:5000 \
  ai-coding-service
```

## 📊 Monitoring and Health Checks

### Health Check Endpoint
```bash
curl http://localhost:5000/odata/ai_srv
```

Expected response:
```json
{
  "d": {
    "EntitySets": ["AI_CODING_RATE"]
  }
}
```

### Logging

Add logging configuration in production:

```python
# In app/service.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

## 🧪 CI/CD Pipeline

### GitHub Actions Example

Create `.github/workflows/test.yml`:

```yaml
name: Test and Deploy

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.11
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        pytest --cov=app --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v2
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v2
    - name: Deploy to production
      run: |
        # Add your deployment commands here
        echo "Deploying to production..."
```

## 📈 Performance Tuning

### Connection Pooling

For production, add connection pooling:

```python
from hdbcli import dbapi
from queue import Queue

connection_pool = Queue(maxsize=10)

def get_pooled_connection():
    if not connection_pool.empty():
        return connection_pool.get()
    return get_db_connection()

def return_connection(conn):
    if connection_pool.qsize() < 10:
        connection_pool.put(conn)
    else:
        conn.close()
```

### Gunicorn Configuration

Production deployment with Gunicorn:

```bash
gunicorn \
  --workers 4 \
  --worker-class sync \
  --bind 0.0.0.0:5000 \
  --timeout 30 \
  --access-logfile - \
  --error-logfile - \
  app.service:app
```

## 🔍 Testing in Production

### Smoke Tests

```bash
#!/bin/bash
BASE_URL="https://your-production-url.com"

# Test service document
curl -f $BASE_URL/odata/ai_srv || exit 1

# Test metadata
curl -f $BASE_URL/odata/ai_srv/\$metadata || exit 1

# Test data endpoint
curl -f $BASE_URL/odata/ai_srv/AI_CODING_RATE || exit 1

echo "✅ All smoke tests passed"
```

### Load Testing

Using Apache Bench:
```bash
ab -n 1000 -c 10 http://localhost:5000/odata/ai_srv/AI_CODING_RATE
```

Using k6:
```javascript
import http from 'k6/http';
import { check } from 'k6';

export default function () {
  const res = http.get('http://localhost:5000/odata/ai_srv/AI_CODING_RATE');
  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
```

## 📞 Support and Troubleshooting

### Common Issues

**Issue**: Service won't start  
**Solution**: Check `.env` file exists and has correct HANA credentials

**Issue**: Tests fail  
**Solution**: Ensure all dependencies installed: `pip install -r requirements.txt`

**Issue**: Connection timeout  
**Solution**: Verify HANA host is accessible and port is correct (usually 443 or 30015)

### Getting Help

1. Check [README.md](README.md) for full documentation
2. Review [QUICKSTART.md](QUICKSTART.md) for setup guide
3. Check GitHub Issues: https://github.com/LawrenceBi/lawclaw_demo/issues
4. Contact development team

---

**Last Updated**: March 5, 2026  
**Version**: 1.0.0  
**Repository**: https://github.com/LawrenceBi/lawclaw_demo
