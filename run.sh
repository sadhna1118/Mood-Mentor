#!/usr/bin/env bash
set -e

echo "============================================================"
echo "Starting MoodMentor Platform (Local Virtualenv Mode)"
echo "============================================================"

# Check if Python is installed
command -v python3 >/dev/null 2>&1 || { echo >&2 "Python 3 is required but not installed. Aborting."; exit 1; }

# Initialize virtualenv if absent
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment in ./venv..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt

# Seed Demo data
echo "Seeding demo user and 14-day history..."
python scripts/seed_demo_data.py

# Launch FastAPI and Streamlit in background/foreground
echo "Starting FastAPI on http://127.0.0.1:8000..."
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "Starting Streamlit UI on http://127.0.0.1:8501..."
streamlit run ui/app.py --server.port 8501

# Cleanup on exit
kill $API_PID
