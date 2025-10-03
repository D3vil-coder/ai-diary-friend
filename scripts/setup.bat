@echo off
echo ==========================================
echo   AI Diary Friend - Setup Script
echo ==========================================

echo.
echo [1/8] Checking prerequisites...

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)
echo ✓ Python is installed

:: Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org
    pause
    exit /b 1
)
echo ✓ Node.js is installed

:: Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not installed or not running
    echo Please install Docker Desktop from https://docker.com
    pause
    exit /b 1
)
echo ✓ Docker is installed

echo.
echo [2/8] Creating project directories...
mkdir data\chroma 2>nul
mkdir logs 2>nul
mkdir static 2>nul
echo ✓ Directories created

echo.
echo [3/8] Setting up Python virtual environment...
if not exist venv (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

echo.
echo [4/8] Activating virtual environment and installing Python dependencies...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r backend\requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo ✓ Python dependencies installed

echo.
echo [5/8] Installing Node.js dependencies...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Node.js dependencies
    cd ..
    pause
    exit /b 1
)
cd ..
echo ✓ Node.js dependencies installed

echo.
echo [6/8] Setting up environment file...
if not exist .env (
    copy .env.example .env
    echo ✓ Environment file created from template
    echo.
    echo IMPORTANT: Please edit the .env file and add your API keys:
    echo - GEMINI_API_KEY: Get from https://makersuite.google.com/app/apikey
    echo - SUPABASE_URL and SUPABASE_KEY: Get from https://supabase.com (optional)
    echo.
    pause
) else (
    echo ✓ Environment file already exists
)

echo.
echo [7/8] Starting Docker services...
docker-compose up -d postgres redis
if %errorlevel% neq 0 (
    echo ERROR: Failed to start Docker services
    echo Make sure Docker Desktop is running
    pause
    exit /b 1
)
echo ✓ Docker services started (PostgreSQL and Redis)

echo.
echo [8/8] Waiting for services to initialize...
timeout /t 10 /nobreak >nul
echo ✓ Services should be ready

echo.
echo ==========================================
echo   Setup Complete! 🎉
echo ==========================================
echo.
echo Next steps:
echo 1. Edit the .env file with your API keys
echo 2. Run: scripts\run.bat
echo.
echo Services running:
echo - PostgreSQL: localhost:5432
echo - Redis: localhost:6379
echo - Redis GUI: http://localhost:8081 (admin/admin)
echo - PostgreSQL GUI: http://localhost:8082 (admin@diary.local/admin)
echo.
pause