# Quick Start Guide

## Prerequisites

- Python 3.11+ (or Docker)
- Access to SAP HANA database
- HANA DB credentials

## Option 1: Local Setup (Recommended for Development)

### 1. Setup

```bash
cd ai_coding_service
./setup.sh
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your HANA credentials
nano .env  # or use your preferred editor
```

### 3. Run Tests (TDD Verification)

```bash
# Activate virtual environment (if created)
source venv/bin/activate

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=term-missing
```

### 4. Start Service

```bash
python app/service.py
```

Service will be available at: `http://localhost:5000`

## Option 2: Docker Setup (Recommended for Production)

### 1. Configure

```bash
cp .env.example .env
# Edit .env with your HANA credentials
```

### 2. Build and Run

```bash
# Using docker-compose (easiest)
docker-compose up --build

# Or using Docker directly
docker build -t ai-coding-service .
docker run -p 5000:5000 --env-file .env ai-coding-service
```

## Verify Installation

Test the service with curl:

```bash
# Check service document
curl http://localhost:5000/odata/ai_srv

# Check metadata
curl http://localhost:5000/odata/ai_srv/\$metadata

# Get all records
curl http://localhost:5000/odata/ai_srv/AI_CODING_RATE

# Filter by TeamId
curl "http://localhost:5000/odata/ai_srv/AI_CODING_RATE?\$filter=TeamId%20eq%20'note'"
```

## Common Issues

### Python venv fails
If `python3 -m venv` fails, install venv:
```bash
sudo apt install python3.11-venv  # Debian/Ubuntu
```

Or install globally:
```bash
pip3 install --user -r requirements.txt
```

### HANA Connection Error
Verify your `.env` settings:
- `HANA_HOST` - correct hostname
- `HANA_PORT` - usually 443 or 30015
- `HANA_USER` - valid username
- `HANA_PASSWORD` - correct password
- `HANA_SCHEMA` - schema containing AI_CODING_RATE table

### Port Already in Use
Change the port in `.env`:
```env
FLASK_PORT=5001
```

## Next Steps

- See [README.md](README.md) for full API documentation
- Check [tests/](tests/) for TDD test examples
- Review [app/service.py](app/service.py) for implementation details
