# Semantic Search OSCE Agent - Setup Guide

## Overview
This is a Socratic AI OSCE (Objective Structured Clinical Examination) agent that uses semantic caching with Redis to simulate medical patient encounters. The system uses Bell's Palsy as the case study.

## Features
- **Semantic Caching**: Fast response retrieval using Redis vector search
- **LLM Fallback**: GPT-4o for questions not in cache
- **Voice Synthesis**: Google Cloud TTS or Edge TTS for patient responses
- **SOAP Note Generation**: Automatic clinical documentation
- **Interactive UI**: Gradio-based chat interface

## Prerequisites

### 1. Install Redis
You need Redis running for the semantic cache to work.

**Windows (using Chocolatey):**
```bash
choco install redis-64
redis-server
```

**Windows (using WSL/Docker):**
```bash
# Install Docker Desktop for Windows
# Then run:
docker run -d -p 6379:6379 redis:8.0.3
```

**Alternative - Manual Download:**
- Download Redis from: https://github.com/microsoftarchive/redis/releases
- Extract and run `redis-server.exe`

### 2. Install Python Dependencies

```bash
cd Semantic_Search
pip install -r requirements.txt
```

Or using uv (faster):
```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the `Semantic_Search` directory:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-openai-key-here
REDIS_URL=redis://localhost:6379
```

## Running the Application

### Option 1: Basic App (app.py)
Simple chat interface with LLM fallback:

```bash
cd Semantic_Search/socratic_ai
python app.py
```

Then open: http://localhost:7860

### Option 2: Advanced App (appv2.py)
Enhanced version with voice synthesis and SOAP notes:

```bash
cd Semantic_Search/socratic_ai
python appv2.py
```

Then open: http://localhost:7860

## Testing

Run the test suite:
```bash
cd Semantic_Search/socratic_ai
python tests.py
```

## Application Structure

```
Semantic_Search/
├── bells_palsy_case.csv          # Case data (Q&A pairs)
├── docker-compose.yml             # Redis container config
├── requirements.txt               # Python dependencies
├── socratic_ai/
│   ├── app.py                    # Basic Gradio app
│   ├── appv2.py                  # Advanced app with TTS
│   ├── tests.py                  # Test suite
│   ├── osce_agent.ipynb          # Jupyter notebook demo
│   └── README.md                 # Component docs
└── L2.ipynb - L5.ipynb           # Learning notebooks
```

## How It Works

1. **Data Loading**: Reads `bells_palsy_case.csv` with doctor questions and patient responses
2. **Cache Priming**: Stores Q&A pairs in Redis with vector embeddings
3. **Semantic Search**: User questions are matched against cached questions using cosine similarity
4. **LLM Fallback**: If no cache hit (distance > 0.2), GPT-4o generates contextual response
5. **Voice Synthesis**: Response is converted to speech using Google Cloud TTS or Edge TTS
6. **SOAP Documentation**: Clinical notes are automatically extracted and organized

## Troubleshooting

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping` should return `PONG`
- Check REDIS_URL in `.env` matches your Redis instance

### OpenAI API Errors
- Verify your API key is valid in `.env`
- Check you have API credits available

### Google Cloud TTS Issues
- App automatically falls back to Edge TTS if Google Cloud isn't configured
- For Google TTS, set GOOGLE_APPLICATION_CREDENTIALS environment variable

### Import Errors
- Reinstall dependencies: `pip install -r requirements.txt`
- Use Python 3.9+ (currently using 3.13.5 ✓)

## Example Questions to Try

- "What brings you in today?"
- "When did this start?"
- "Do you have any pain?"
- "Can you smile for me?"
- "Do you have diabetes?"
- "Close your eyes tight."

## Next Steps

1. Start Redis server
2. Install Python dependencies
3. Configure your `.env` file with API keys
4. Run `python socratic_ai/app.py`
5. Open http://localhost:7860 in your browser
6. Interview the virtual patient!

---
Generated: 2025-11-23
