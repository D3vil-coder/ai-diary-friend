@echo off
cd /d "%~dp0.."

echo Starting AI Diary Friend...

echo [1/3] Starting Docker services...
docker-compose up -d postgres redis
timeout /t 5 /nobreak >nul

echo [2/3] Starting backend...
start "Backend" cmd /k "venv\Scripts\activate.bat && cd backend\app && python main.py"

echo [3/3] Starting frontend...
start "Frontend" cmd /k "cd frontend && npm start"

echo.
echo ✓ Application starting...
echo ✓ Backend: http://localhost:8000
echo ✓ Frontend: http://localhost:3000
echo.
timeout /t 3 /nobreak >nul
start http://localhost:3000

pause
