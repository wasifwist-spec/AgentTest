# Quick Start Guide

## You're almost ready to run the app! 🚀

### What's Been Done ✓
- [x] Repository cloned from GitHub
- [x] Python dependencies installed
- [x] Environment file created (`.env`)
- [x] Setup documentation created
- [x] Launch scripts created

### Next Steps

#### 1. Install and Start Redis

**Option A - Using Docker (Recommended):**
```bash
docker run -d -p 6379:6379 --name redis-semantic redis:8.0.3
```

**Option B - Using Chocolatey (Windows):**
```bash
choco install redis-64
redis-server
```

**Option C - Manual Install:**
- Download: https://github.com/microsoftarchive/redis/releases
- Extract and run `redis-server.exe`

#### 2. Add Your OpenAI API Key

Edit [.env](file:./.env) and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Get your key from: https://platform.openai.com/api-keys

#### 3. Run the Application

**Basic Version (app.py):**
```bash
start-app.bat
```
Or manually:
```bash
cd socratic_ai
python app.py
```

**Advanced Version (appv2.py) - with Voice & SOAP Notes:**
```bash
start-app-v2.bat
```
Or manually:
```bash
cd socratic_ai
python appv2.py
```

#### 4. Open in Browser

Once the app starts, open: **http://localhost:7860**

### Test Questions

Try asking the virtual patient:
- "What brings you in today?"
- "When did this start?"
- "Can you smile for me?"
- "Do you have any pain?"
- "Close your eyes tight."

### Troubleshooting

**Can't connect to Redis?**
- Make sure Redis is running: `redis-cli ping` (should return "PONG")
- Check your REDIS_URL in `.env`

**OpenAI API errors?**
- Verify your API key is correct
- Check you have available credits

**Import errors?**
- Dependencies should already be installed
- If issues persist: `pip install -r requirements.txt`

### What This App Does

This is a **Socratic AI OSCE (medical case) agent** that simulates a patient with Bell's Palsy:

1. **Semantic Cache**: Fast responses using Redis vector search
2. **LLM Fallback**: GPT-4o answers questions not in the cache
3. **Voice Synthesis**: Patient responses are spoken (v2 only)
4. **SOAP Notes**: Automatic clinical documentation (v2 only)

### File Structure

```
Semantic_Search/
├── .env                       ← Your API keys (edit this!)
├── start-app.bat             ← Launch basic app
├── start-app-v2.bat          ← Launch advanced app
├── SETUP.md                  ← Detailed setup guide
├── QUICKSTART.md             ← This file
├── bells_palsy_case.csv      ← Case data
└── socratic_ai/
    ├── app.py                ← Basic Gradio app
    ├── appv2.py              ← Advanced app with TTS
    └── tests.py              ← Test suite
```

---

**Ready to start?** Just install Redis and add your API key! 🎉
