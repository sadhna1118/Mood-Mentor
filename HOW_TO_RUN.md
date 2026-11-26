# 🌿 MoodMentor — Complete Setup & Run Guide

Welcome to **MoodMentor**! Follow this quick guide to run the complete platform on any Windows, macOS, or Linux laptop in under 2 minutes.

---

## ⚡ Super-Quick Start (Recommended)

### On Windows:
**Option 1 (Double-Click):**
- Just double-click **`run.bat`**.
- It will automatically set up the virtual environment, install packages, seed the database, start the FastAPI backend, and open the Streamlit UI in your browser!

**Option 2 (PowerShell):**
```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

---

### On macOS / Linux:
```bash
chmod +x run.sh
./run.sh
```

---

## 🛠️ Manual Step-by-Step Run (Alternative)

If you prefer to run each step manually:

1. **Create & activate virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Seed demo data (14-day history with 85% acceptance rate):**
   ```bash
   python scripts/seed_demo_data.py
   ```

4. **Start the FastAPI backend (Terminal 1):**
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   *Swagger Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)*

5. **Start the Streamlit UI (Terminal 2):**
   ```bash
   streamlit run ui/app.py --server.port 8501
   ```
   *Sanctuary Dashboard: [http://localhost:8501](http://localhost:8501)*

---

## 🐳 Docker Run (Optional)

If Docker is installed:
```bash
docker compose up --build
```
- Frontend: [http://localhost:8501](http://localhost:8501)
- Backend API: [http://localhost:8000](http://localhost:8000)

---

## 🔑 Account Setup & Login

1. **Create Account in UI:** Open [http://localhost:8501](http://localhost:8501) and use **Create Account** in the sidebar to register your own secure account.
2. **Optional Demo Seed:** Set `DEMO_USER_PASSWORD` in your `.env` file and run `python scripts/seed_demo_data.py` to generate a sample 14-day reflection history.

---

## 🧪 Run Tests & Benchmarks

To verify the test suite and latency SLA:
```bash
# 1. Run all 31 Unit, Integration & Security Tests
pytest -v

# 2. Concurrency & Latency Benchmark (p95 < 500ms SLA)
python scripts/benchmark_latency.py

# 3. Model Calibration & Zero-Leakage Evaluation
python scripts/evaluate_model.py
```
