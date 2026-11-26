# PowerShell runner script for MoodMentor on Windows
$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Starting MoodMentor Platform (Windows Local Mode)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 0. Check / create venv if needed
if (-not (Test-Path "venv")) {
    Write-Host "`n[Setup] Virtual environment not found. Creating ./venv..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "[Setup] Installing required packages from requirements.txt (this may take a minute on first run)..." -ForegroundColor Yellow
    .\venv\Scripts\pip install -r requirements.txt
}

# 1. Seed demo data
Write-Host "`n[1/3] Verifying database schema & seeding demo dataset..." -ForegroundColor Yellow
if (Test-Path "venv\Scripts\python.exe") {
    .\venv\Scripts\python.exe scripts/seed_demo_data.py
} else {
    python scripts/seed_demo_data.py
}

# 2. Launch FastAPI backend in background job
Write-Host "`n[2/3] Starting FastAPI backend on http://127.0.0.1:8000..." -ForegroundColor Yellow
$apiJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    if (Test-Path "venv\Scripts\python.exe") {
        .\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
    } else {
        python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
    }
}

Start-Sleep -Seconds 4

# 3. Launch Streamlit UI
Write-Host "`n[3/3] Launching Streamlit Dashboard on http://127.0.0.1:8501..." -ForegroundColor Green
Write-Host "Press Ctrl+C to terminate application.`n" -ForegroundColor DarkGray

try {
    if (Test-Path "venv\Scripts\streamlit.exe") {
        .\venv\Scripts\streamlit.exe run ui/app.py --server.port 8501
    } else {
        streamlit run ui/app.py --server.port 8501
    }
} finally {
    Write-Host "`nStopping FastAPI background server..." -ForegroundColor Yellow
    Stop-Job $apiJob -ErrorAction SilentlyContinue
    Remove-Job $apiJob -ErrorAction SilentlyContinue
    Write-Host "MoodMentor platform stopped cleanly." -ForegroundColor Green
}
