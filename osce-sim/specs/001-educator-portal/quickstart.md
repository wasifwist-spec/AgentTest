# EdAI Educator Portal - Quick Start Guide

**Feature**: 001-educator-portal
**Date**: 2025-11-16
**Target**: Developers implementing the EdAI platform

## Overview

This guide provides step-by-step instructions to set up the development environment and implement the EdAI Educator Portal.

**What You'll Build**:
- ✅ AI-powered worksheet and lesson plan generation
- ✅ Content library with search and versioning
- ✅ PDF/Word export functionality
- ✅ Email/password authentication
- ✅ 500MB storage quota per educator

**Tech Stack**: Next.js 15 + React 19 (frontend), Python FastAPI (backend), PostgreSQL 16, OpenAI GPT-4o, Cloudflare R2

---

## Prerequisites

**Required Software**:
- Node.js 22 LTS ([download](https://nodejs.org/))
- Python 3.12+ ([download](https://www.python.org/downloads/))
- PostgreSQL 16+ ([download](https://www.postgresql.org/download/))
- Git ([download](https://git-scm.com/downloads))

**Required Accounts** (free tiers available):
- OpenAI API key ([get key](https://platform.openai.com/api-keys))
- Cloudflare account for R2 storage ([sign up](https://cloudflare.com))
- Vercel account for deployment ([sign up](https://vercel.com))
- AWS account for ECS deployment ([sign up](https://aws.amazon.com))

**Recommended Tools**:
- VS Code with extensions: Python, TypeScript, PostgreSQL
- Docker Desktop (for local PostgreSQL)
- Postman or Thunder Client (API testing)

---

## Project Structure

```
eduai-platform/
├── backend/                 # Python FastAPI backend
│   ├── src/
│   │   ├── models/          # Database models
│   │   ├── services/        # Business logic
│   │   ├── api/             # API routes
│   │   └── config/          # Configuration
│   ├── tests/               # Backend tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # Next.js frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Next.js pages
│   │   └── services/        # API client
│   ├── tests/               # Frontend tests
│   ├── package.json
│   └── .env.local.example
├── shared/                  # Shared TypeScript types
├── specs/                   # Feature specifications
└── .specify/                # Spec-kit configuration
```

---

## Step 1: Clone and Setup Repository

```bash
# Clone the repository
cd /c/Users/wasif/eduai-platform

# Initialize git (if not already done)
git init
git checkout -b 001-educator-portal

# Review planning documents
cat specs/001-educator-portal/spec.md
cat specs/001-educator-portal/plan.md
cat specs/001-educator-portal/research.md
```

---

## Step 2: Database Setup

### Option A: Docker (Recommended)

```bash
# Start PostgreSQL with Docker
docker run --name eduai-postgres \
  -e POSTGRES_USER=eduai \
  -e POSTGRES_PASSWORD=dev_password \
  -e POSTGRES_DB=eduai_dev \
  -p 5432:5432 \
  -d postgres:16

# Verify connection
docker exec -it eduai-postgres psql -U eduai -d eduai_dev
```

### Option B: Local Installation

```bash
# Create database
createdb eduai_dev

# Create user
psql -d eduai_dev -c "CREATE USER eduai WITH PASSWORD 'dev_password';"
psql -d eduai_dev -c "GRANT ALL PRIVILEGES ON DATABASE eduai_dev TO eduai;"
```

### Initialize Schema

```bash
# Run initialization script from data-model.md
psql -U eduai -d eduai_dev -f specs/001-educator-portal/scripts/init_schema.sql
```

---

## Step 3: Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
```

**Edit `.env`**:
```bash
# Database
DATABASE_URL=postgresql://eduai:dev_password@localhost:5432/eduai_dev

# AI Providers
OPENAI_API_KEY=sk-proj-...your-key...
ANTHROPIC_API_KEY=sk-ant-...your-key...

# Cloudflare R2
R2_ACCESS_KEY_ID=...
R2_SECRET_ACCESS_KEY=...
R2_BUCKET_NAME=edai-content
R2_ACCOUNT_ID=...

# Security
NEXTAUTH_SECRET=...generate-with-openssl-rand-base64-32...
JWT_SECRET=...generate-with-openssl-rand-base64-32...

# Environment
ENVIRONMENT=development
DEBUG=true
```

**Start backend server**:
```bash
uvicorn src.main:app --reload --port 8000

# Server starts at http://localhost:8000
# API docs at http://localhost:8000/docs
```

---

## Step 4: Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Copy environment template
cp .env.local.example .env.local
```

**Edit `.env.local`**:
```bash
# API
NEXT_PUBLIC_API_URL=http://localhost:8000/v1

# NextAuth
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=...same-as-backend...

# Database (for NextAuth session storage)
DATABASE_URL=postgresql://eduai:dev_password@localhost:5432/eduai_dev
```

**Start frontend server**:
```bash
npm run dev

# Server starts at http://localhost:3000
```

---

## Step 5: Test the Application

### 1. Create an Account

```bash
# Using curl
curl -X POST http://localhost:8000/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test1234!",
    "name": "Dr. Test User",
    "institution": "Test Hospital",
    "specialty": "Cardiology"
  }'
```

### 2. Login

Open browser: [http://localhost:3000/auth/signin](http://localhost:3000/auth/signin)

- Email: `test@example.com`
- Password: `Test1234!`

### 3. Generate Worksheet

```bash
# Get access token from login response
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Generate worksheet
curl -X POST http://localhost:8000/v1/content/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "worksheet",
    "topic": "Cardiac Arrhythmias",
    "title": "ECG Interpretation Quiz",
    "difficulty_level": "intern",
    "parameters": {
      "question_count": 10,
      "question_types": ["multiple_choice", "case_scenario"]
    }
  }'

# Response: {"content_id": "...", "status": "generating"}

# Check status
curl http://localhost:8000/v1/content/{content_id} \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Search Content

```bash
curl "http://localhost:8000/v1/content/search?q=cardiology&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Export to PDF

```bash
curl -X POST http://localhost:8000/v1/export/pdf \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content_id": "...",
    "options": {
      "include_answer_key": true,
      "page_format": "A4"
    }
  }'

# Poll for completion
curl http://localhost:8000/v1/export/{export_id} \
  -H "Authorization: Bearer $TOKEN"

# Download from returned URL
```

---

## Step 6: Run Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run specific test file
pytest tests/test_content_service.py

# Run with coverage
pytest --cov=src --cov-report=html
```

### Frontend Tests

```bash
cd frontend

# Run unit tests
npm test

# Run E2E tests
npm run test:e2e

# Run specific test
npm test -- WorksheetForm.test.tsx
```

---

## Step 7: Database Migrations

```bash
cd backend

# Create migration
alembic revision --autogenerate -m "Add content table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## Common Tasks

### Add New API Endpoint

1. **Define route** in `backend/src/api/routes/content.py`:
```python
@router.get("/content/recent")
async def get_recent_content(
    limit: int = 10,
    current_user: Educator = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Implementation
    pass
```

2. **Add OpenAPI spec** to `specs/001-educator-portal/contracts/api.yaml`

3. **Write tests** in `backend/tests/test_content_routes.py`

4. **Document** in API docs

### Add New Frontend Component

1. **Create component** in `frontend/src/components/`:
```typescript
// frontend/src/components/content/WorksheetCard.tsx
export function WorksheetCard({ worksheet }: { worksheet: Worksheet }) {
  return (
    <div className="card">
      <h3>{worksheet.title}</h3>
      <p>{worksheet.topic}</p>
    </div>
  );
}
```

2. **Write tests** in `frontend/tests/unit/WorksheetCard.test.tsx`

3. **Add to Storybook** (optional): `WorksheetCard.stories.tsx`

### Debug AI Generation Issues

```bash
# Check logs
tail -f backend/logs/app.log

# Test OpenAI connection
python
>>> from openai import OpenAI
>>> client = OpenAI(api_key="sk-...")
>>> response = client.chat.completions.create(
...     model="gpt-4o",
...     messages=[{"role": "user", "content": "Test"}]
... )

# Monitor token usage
curl https://api.openai.com/v1/usage \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### Monitor Storage Usage

```sql
-- Check storage per educator
SELECT id, email, storage_used,
       ROUND(storage_used * 100.0 / 524288000, 2) AS percent_used
FROM educators
ORDER BY storage_used DESC
LIMIT 10;

-- Find educators near limit (80%)
SELECT id, email, storage_used
FROM educators
WHERE storage_used > 419430400;
```

---

## Deployment

### Frontend (Vercel)

```bash
cd frontend

# Install Vercel CLI
npm install -g vercel

# Deploy
vercel

# Set environment variables in Vercel dashboard
# - NEXT_PUBLIC_API_URL
# - NEXTAUTH_URL
# - NEXTAUTH_SECRET
# - DATABASE_URL
```

### Backend (AWS ECS)

```bash
cd backend

# Build Docker image
docker build -t eduai-backend .

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag eduai-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/eduai-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/eduai-backend:latest

# Update ECS service
aws ecs update-service --cluster eduai-cluster --service eduai-backend-service --force-new-deployment
```

### Database (AWS RDS)

1. Create PostgreSQL 16 instance (db.t3.small)
2. Enable automated backups (7-day retention)
3. Enable Multi-AZ deployment
4. Run init_schema.sql via psql
5. Update DATABASE_URL in backend environment

---

## Troubleshooting

### Issue: Database connection failed

```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Test connection
psql -U eduai -d eduai_dev -h localhost

# Check logs
docker logs eduai-postgres
```

### Issue: OpenAI rate limit exceeded

```python
# Implement exponential backoff
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(multiplier=1, min=4, max=60), stop=stop_after_attempt(5))
async def generate_with_retry(prompt: str):
    return await openai_client.chat.completions.create(...)
```

### Issue: Frontend can't connect to backend

1. Check CORS settings in `backend/src/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

2. Verify NEXT_PUBLIC_API_URL in `.env.local`

3. Check backend is running: `curl http://localhost:8000/health`

### Issue: Search is slow (> 2 seconds)

```sql
-- Rebuild search index
REINDEX INDEX idx_content_search_vector;

-- Analyze table
ANALYZE content;

-- Check query plan
EXPLAIN ANALYZE
SELECT * FROM content
WHERE search_vector @@ to_tsquery('english', 'cardiology');
```

---

## Performance Benchmarks

**Target Metrics** (from spec.md):
- ✅ Content generation: < 30 sec (target: < 20 sec avg)
- ✅ Search queries: < 2 sec for 500 items
- ✅ Concurrent users: 50 simultaneous generations
- ✅ Page load: < 3 sec initial, < 1 sec navigation

**How to Test**:
```bash
# Backend load test with Apache Bench
ab -n 100 -c 10 http://localhost:8000/v1/content/search?q=cardiology

# Frontend performance
npm run lighthouse -- --only-categories=performance

# Database query performance
EXPLAIN ANALYZE SELECT * FROM content WHERE ...;
```

---

## Next Steps

1. ✅ Review [spec.md](spec.md) for complete requirements
2. ✅ Review [research.md](research.md) for technology decisions
3. ✅ Review [data-model.md](data-model.md) for database schema
4. ✅ Review [contracts/api.yaml](contracts/api.yaml) for API endpoints
5. **Run `/speckit.tasks`** to generate implementation tasks
6. **Run `/speckit.implement`** to execute all tasks

---

## Resources

- **API Documentation**: http://localhost:8000/docs (auto-generated by FastAPI)
- **Next.js Docs**: https://nextjs.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/16/
- **OpenAI API Reference**: https://platform.openai.com/docs/api-reference
- **Cloudflare R2 Docs**: https://developers.cloudflare.com/r2/

---

**Questions or Issues?**

- Create an issue in the repository
- Review troubleshooting section above
- Check planning documents in `specs/001-educator-portal/`

**Happy coding!** 🚀
