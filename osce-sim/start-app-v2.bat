@echo off
echo ========================================
echo Semantic Search OSCE Agent v2 Launcher
echo (With Voice Synthesis & SOAP Notes)
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please create a .env file with your OPENAI_API_KEY
    echo.
    echo Example:
    echo OPENAI_API_KEY=sk-your-key-here
    echo REDIS_URL=redis://localhost:6379
    echo.
    pause
)

REM Check if Redis is running
echo Checking Redis connection...
python -c "import redis; r = redis.Redis(host='localhost', port=6379); r.ping(); print('✓ Redis is running')" 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Cannot connect to Redis!
    echo.
    echo Please start Redis first:
    echo   Option 1: redis-server
    echo   Option 2: docker run -d -p 6379:6379 redis:8.0.3
    echo.
    pause
    exit /b 1
)

echo.
echo Starting Socratic AI OSCE Agent v2...
echo.
echo The app will be available at: http://localhost:7860
echo.

cd socratic_ai
python appv2.py

pause
