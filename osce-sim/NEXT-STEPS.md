# How to Run the Semantic Search App - Final Steps

## Current Status
✅ Repository cloned
✅ Python dependencies installed
✅ Environment files created
✅ Scripts created
❌ **Redis Stack needed** (required for RediSearch module)

## The Issue
This app requires **Redis Stack** (not basic Redis) for the semantic caching feature. Unfortunately:
- Docker is not installed on your system
- Redis Stack Windows binaries are not easily downloadable via curl

## Your Options

### Option 1: Install Docker Desktop (Recommended - Most Reliable)

1. **Download Docker Desktop for Windows:**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download and install Docker Desktop
   - Restart your computer if prompted

2. **Start Docker Desktop:**
   - Open Docker Desktop application
   - Wait for it to fully start (whale icon in system tray)

3. **Run Redis Stack:**
   ```bash
   docker run -d -p 6379:6379 --name redis-stack redis/redis-stack:latest
   ```

4. **Run the app:**
   ```bash
   cd c:\Users\wasif\motivational-app\Semantic_Search\socratic_ai
   python run_app.py
   ```

5. **Open in browser:** http://localhost:7860

---

### Option 2: Use Redis Cloud (Free - No Installation)

1. **Sign up for Redis Cloud:**
   - Go to: https://redis.com/try-free/
   - Create a free account
   - Click "Create Database"

2. **Configure your database:**
   - Select **Redis Stack** (includes RediSearch)
   - Choose the free tier
   - Note your connection details

3. **Update your .env file:**
   Edit `c:\Users\wasif\motivational-app\Semantic_Search\.env`:
   ```
   REDIS_URL=redis://default:YOUR_PASSWORD@YOUR_HOST:YOUR_PORT
   OPENAI_API_KEY=sk-your-key-here  # Optional
   ```

4. **Run the app:**
   ```bash
   cd c:\Users\wasif\motivational-app\Semantic_Search\socratic_ai
   python run_app.py
   ```

5. **Open in browser:** http://localhost:7860

---

### Option 3: Manual Redis Stack Installation

1. **Visit Redis Downloads:**
   - Go to: https://redis.io/downloads/
   - Look for "Redis Stack Server"
   - Download the Windows installer

2. **Install and Run:**
   - Run the installer
   - Start `redis-stack-server.exe`

3. **Verify it's working:**
   ```bash
   redis-cli
   > MODULE LIST
   ```
   You should see "search" in the list

4. **Run the app:**
   ```bash
   cd c:\Users\wasif\motivational-app\Semantic_Search\socratic_ai
   python run_app.py
   ```

5. **Open in browser:** http://localhost:7860

---

### Option 4: Use WSL2 (If you have Windows Subsystem for Linux)

```bash
# In WSL terminal
curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list

sudo apt-get update
sudo apt-get install redis-stack-server

redis-stack-server
```

Then from Windows Command Prompt:
```bash
cd c:\Users\wasif\motivational-app\Semantic_Search\socratic_ai
python run_app.py
```

---

## Recommended: Option 1 (Docker Desktop)

Docker Desktop is the easiest and most reliable option because:
- One-command installation of Redis Stack
- Easy to start/stop
- No configuration needed
- Widely used for development

**After installing Docker:**
```bash
docker run -d -p 6379:6379 --name redis-stack redis/redis-stack:latest
cd c:\Users\wasif\motivational-app\Semantic_Search\socratic_ai
python run_app.py
```

Then open: **http://localhost:7860**

---

## What the App Does

Once running, you can:
- Interview a virtual Bell's Palsy patient
- Ask medical history questions
- Perform physical exam commands
- Get instant responses from the semantic cache
- See how semantic search finds similar questions

**Example Questions:**
- "What brings you in today?"
- "When did this start?"
- "Can you smile for me?"
- "Do you have any pain?"

---

## Files Created for You

- [.env](file:///c:/Users/wasif/motivational-app/Semantic_Search/.env) - Environment configuration
- [run_app.py](file:///c:/Users/wasif/motivational-app/Semantic_Search/socratic_ai/run_app.py) - UTF-8 encoding wrapper
- [SETUP.md](file:///c:/Users/wasif/motivational-app/Semantic_Search/SETUP.md) - Detailed setup guide
- [QUICKSTART.md](file:///c:/Users/wasif/motivational-app/Semantic_Search/QUICKSTART.md) - Quick reference
- [REDIS-STACK-INSTRUCTIONS.md](file:///c:/Users/wasif/motivational-app/Semantic_Search/REDIS-STACK-INSTRUCTIONS.md) - Redis Stack details

---

**Need help?** Let me know which option you'd like to pursue and I can guide you through it!
