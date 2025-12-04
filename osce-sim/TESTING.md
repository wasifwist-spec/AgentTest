# Testing the Worksheet Module

## Quick Setup (5 minutes)

### 1. Start PostgreSQL Database

**Option A: Using Docker (Recommended)**
```bash
docker run --name eduai-postgres \
  -e POSTGRES_USER=eduai \
  -e POSTGRES_PASSWORD=dev_password \
  -e POSTGRES_DB=eduai_dev \
  -p 5432:5432 \
  -d postgres:16
```

**Option B: Using existing PostgreSQL**
- Create database: `eduai_dev`
- Update `backend/.env` with your connection details

### 2. Add Your OpenAI API Key

Edit `backend/.env`:
```bash
# Replace this line:
OPENAI_API_KEY=sk-placeholder-key

# With your actual key:
OPENAI_API_KEY=sk-proj-your-actual-openai-key-here
```

### 3. Initialize Database Tables

```bash
cd backend
PYTHONPATH=. python -c "import asyncio; from src.config.database import init_db; asyncio.run(init_db())"
```

Or restart the server (it will create tables automatically on startup).

### 4. Restart Backend Server

Kill the current server (Ctrl+C) and restart:
```bash
cd backend
python src/main.py
```

## Testing the API

### Step 1: Register an Account

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test1234",
    "full_name": "Test Educator",
    "institution": "Medical University"
  }'
```

### Step 2: Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test1234"
  }'
```

**Save the `access_token` from the response!**

### Step 3: Generate Worksheet (Topic-Only Mode)

```bash
curl -X POST http://localhost:8000/worksheet/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{
    "topic_input": "cystic fibrosis"
  }'
```

### Step 4: Generate Worksheet (Detailed Mode)

```bash
curl -X POST http://localhost:8000/worksheet/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{
    "topic_input": "Cystic fibrosis is a genetic disorder that affects the lungs and digestive system. It is caused by mutations in the CFTR gene, leading to thick, sticky mucus production. Key symptoms include chronic cough, frequent lung infections, difficulty breathing, and poor weight gain. Treatment involves airway clearance techniques, antibiotics, and enzyme supplements.",
    "title": "Cystic Fibrosis Worksheet"
  }'
```

## Using the Interactive API Docs

**Easier way to test**: Visit http://localhost:8000/docs

1. Click on any endpoint
2. Click "Try it out"
3. Fill in the parameters
4. Click "Execute"
5. See the response!

The interactive docs handle authentication automatically after you login.

## Expected Output

The worksheet will include:

1. **Topic Overview**: 2-3 paragraphs
2. **Fill-in-the-Blank**: 5 questions + word bank
3. **Multiple Choice**: 5 questions (4 options each)
4. **Open-Ended**: 3 questions with sample answers

Example structure:
```json
{
  "id": "uuid-here",
  "title": "Cystic Fibrosis Worksheet",
  "output_data": {
    "title": "Cystic Fibrosis Worksheet",
    "topic_overview": "Cystic fibrosis (CF) is a life-threatening...",
    "fill_in_blank_questions": [
      {
        "question": "CF is caused by mutations in the ___ gene.",
        "answer": "CFTR"
      }
      // ... 4 more
    ],
    "word_bank": ["CFTR", "mucus", "lungs", "pancreas", "sweat"],
    "multiple_choice_questions": [
      {
        "question": "What is the primary cause of CF?",
        "options": [
          {"option": "A) Viral infection", "is_correct": false},
          {"option": "B) Genetic mutation", "is_correct": true},
          {"option": "C) Environmental factors", "is_correct": false},
          {"option": "D) Bacterial infection", "is_correct": false}
        ],
        "explanation": "CF is caused by mutations in the CFTR gene..."
      }
      // ... 4 more
    ],
    "open_ended_questions": [
      {
        "question": "Explain the pathophysiology of CF...",
        "sample_answer": "CF results from...",
        "grading_criteria": "Look for mention of CFTR, mucus..."
      }
      // ... 2 more
    ]
  },
  "ai_provider": "openai",
  "ai_model": "gpt-4o",
  "generation_time_ms": 12500
}
```

## Troubleshooting

**"Storage quota exceeded"**: Each educator has 500MB. Delete old worksheets or increase quota in settings.

**"Invalid authentication credentials"**: Token expired (60 min). Login again to get new token.

**"No AI services available"**: Check your OpenAI API key in `.env`

**Database connection error**: Ensure PostgreSQL is running on port 5432

## What to Test

1. ✅ **Topic-only mode**: Just "diabetes" → full worksheet
2. ✅ **Detailed mode**: Paste paragraphs → targeted worksheet
3. ✅ **Custom titles**: Override auto-generated title
4. ✅ **Multiple worksheets**: Generate several, check storage tracking
5. ✅ **Authentication**: Try accessing without token (should fail)
6. ✅ **Validation**: Check all 5+5+3 questions are generated
