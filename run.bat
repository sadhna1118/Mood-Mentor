@echo off
title MoodMentor Platform Launcher
echo ============================================================
echo Starting MoodMentor Platform...
echo ============================================================

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.11+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check or create virtualenv
if not exist "venv" (
    echo [Setup] Creating virtual environment in ./venv...
    python -m venv venv
    echo [Setup] Installing dependencies (this may take a minute on first run)...
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

REM Seed database
echo [1/3] Seeding demo database...
python scripts/seed_demo_data.py

REM Start backend in separate window
echo [2/3] Starting FastAPI Backend on http://127.0.0.1:8000...
start "MoodMentor Backend" cmd /k "call venv\Scripts\activate.bat && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

REM Wait 3 seconds
timeout /t 3 /nobreak >nul

REM Start Streamlit UI
echo [3/3] Starting Streamlit Sanctuary UI on http://127.0.0.1:8501...
call venv\Scripts\activate.bat
streamlit run ui/app.py --server.port 8501

pause
