# Redis Stack Required - Installation Instructions

## Problem
The basic Redis version (3.0.504) doesn't support the **RediSearch module** which is required for semantic caching in this application.

You need **Redis Stack** which includes:
- Redis core
- RediSearch module (for vector similarity search)
- RedisJSON module
- And other useful modules

## Solutions

### Option 1: Docker (Recommended - Easiest)

If you have Docker Desktop installed:

```bash
docker run -d --name redis-stack -p 6379:6379 redis/redis-stack:latest
```

Then run the app:
```bash
cd Semantic_Search\socratic_ai
python run_app.py
```

### Option 2: Download Redis Stack for Windows

1. **Download Redis Stack** from the official Redis website:
   - Visit: https://redis.io/downloads/
   - Look for "Redis Stack" Windows version
   - Or direct link: https://redis.io/docs/latest/operate/oss_and_stack/install/install-stack/

2. **Install Redis Stack**:
   - Extract the downloaded file
   - Run `redis-stack-server.exe`

3. **Verify it's running**:
   ```bash
   redis-cli ping
   # Should return: PONG
   ```

4. **Run the app**:
   ```bash
   cd Semantic_Search\socratic_ai
   python run_app.py
   ```

### Option 3: Use WSL2 with Redis Stack

If you have Windows Subsystem for Linux (WSL2):

```bash
# In WSL terminal
curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list

sudo apt-get update
sudo apt-get install redis-stack-server

redis-stack-server
```

Then from Windows PowerShell:
```bash
cd Semantic_Search\socratic_ai
python run_app.py
```

### Option 4: Cloud Redis (Free Tier)

Use a free cloud Redis instance with RedisCloud:

1. Sign up at: https://redis.com/try-free/
2. Create a free database with RediSearch enabled
3. Get your connection details
4. Update `.env` file:
   ```
   REDIS_URL=redis://username:password@your-redis-cloud-host:port
   ```
5. Run the app

## Verification

Once Redis Stack is running, verify it has the required modules:

```bash
redis-cli
> MODULE LIST
```

You should see `search` in the output (this is the RediSearch module).

## Next Steps After Installing Redis Stack

1. **Start Redis Stack**
2. **Add your OpenAI API key** to `.env` (optional but recommended):
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```
3. **Run the application**:
   ```bash
   cd Semantic_Search\socratic_ai
   python run_app.py
   ```
4. **Open in browser**: http://localhost:7860

---

**Note**: The semantic cache will work with just the pre-loaded Q&A pairs even without an OpenAI API key. The API key is only needed when the system encounters a question that's not in the cache.
