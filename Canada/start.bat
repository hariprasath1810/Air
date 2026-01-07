@echo off
echo ========================================
echo Air Canada HR AI Assistant - Startup
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

:: Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org
    pause
    exit /b 1
)

echo [INFO] Starting Backend Server...
echo.

:: Start backend in new window
start "Air Canada Backend" cmd /c "cd backend && python -m venv venv 2>nul & .\venv\Scripts\activate & pip install -r requirements.txt & python run.py"

:: Wait for backend to start
echo [INFO] Waiting for backend to initialize...
timeout /t 10 /nobreak >nul

echo [INFO] Starting Frontend Server...
echo.

:: Start frontend in new window
start "Air Canada Frontend" cmd /c "cd frontend && npm install && npm run dev"

echo.
echo ========================================
echo [SUCCESS] Servers are starting!
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press any key to exit this window...
pause >nul
