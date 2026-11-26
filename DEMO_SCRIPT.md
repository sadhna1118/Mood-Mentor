# 🎙️ MoodMentor: 25-Minute Mentor Review & Live Demo Script

This runbook guides you through an end-to-end, high-impact mentor review covering architecture, engineering rigor, live application demo, and responsible AI guardrails.

---

## ⏱️ Review Schedule Breakdown
- **00:00 – 05:00 (5 min):** System Architecture & Enterprise Security Design
- **05:00 – 15:00 (10 min):** Live End-to-End Platform Demo (Streamlit + FastAPI)
- **15:00 – 20:00 (5 min):** Tests, ML Evaluation, Latency Benchmark, & Honest Limitations
- **20:00 – 25:00 (5 min):** Discussion: Consent, Safe Responses & Non-Diagnostic Wording

---

## Part 1: System Architecture & Security (5 Minutes)
**Speaker Narrative:**
> *"Good morning. Today I am presenting MoodMentor—an end-to-end, production-ready emotional-tone analytics and contextual wellness recommender platform.  
> Rather than treating emotion inference as a black box or a diagnostic tool, MoodMentor is architected as an explainable, multi-stage pipeline:  
> 1. Raw user reflections enter through our FastAPI REST API.  
> 2. Stage 1 executes our Crisis Safety Guardrail. If urgent self-harm or distress is detected, ordinary suggestions are bypassed immediately to display verified human support helplines.  
> 3. Stage 2 executes text normalization and a rapid VADER polarity baseline.  
> 4. Stage 3 runs our warm-singleton DistilBERT multi-label emotion engine, calibrated with Shannon entropy uncertainty scoring.  
> 5. Stage 4 maps tone signals to contextual, non-diagnostic wellness supports using a contextual bandit that adapts to user feedback over time.  
> 6. At rest, all sensitive reflections in PostgreSQL are encrypted with 256-bit AES Fernet keys, and every single endpoint enforces strict IDOR authorization filtering."*

**Visual Reference:**
- Point to the Mermaid architecture diagram in [README.md](file:///./README.md).
- Highlight the separation between the presentation tier (Streamlit) and the API tier (FastAPI).

---

## Part 2: End-to-End Live Demo (10 Minutes)

### Step 1: Authentication & Privacy Consent Gate (1 min)
1. Navigate to Streamlit at `http://127.0.0.1:8501`.
2. In the sidebar, select **Sign In**.
3. Enter your registered account credentials (or the local demo account configured via `.env` during `seed_demo_data.py`).
4. Click **Sign In**. Note that the sidebar instantly shows:
   - Signed-in identity: *Dr. Maya Lin*
   - Privacy Mode: *Active Opt-In*
   - Subtle persistent non-diagnostic disclaimer banner.

---

### Step 2: Nuanced Entry Analysis & Pipeline Visualizer (3 min)
1. In the **🔬 Live Pipeline Visualizer** tab, click the **🎭 Mixed Nuanced Entry** sample button:
   > *"I am so excited and proud of the new leadership role, but honestly terrified of failing and letting my team down."*
2. Click **⚡ Run Pipeline Analysis**.
3. Walk the mentor through the live execution trace:
   - **Stage Latencies:** Preprocessing (~1 ms), VADER (~2 ms), DistilBERT (~40 ms), Total (< 60 ms). Highlight that total latency is well below our 500 ms SLA.
   - **Confidence Clarity Signal:** Point out the *"Mixed / Low-Confidence Signal"* badge, explaining how Shannon entropy detected balanced probabilities between `joy` and `fear`.
   - **Probability Bars:** View the horizontal bar chart showing dual primary signals (`joy: ~0.50`, `fear: ~0.35`).
   - **VADER Polarity:** Show the compound score reflecting positive baseline valence.

---

### Step 3: Interactive Suggestions & 1-Click Feedback (2 min)
1. Point to the right-hand column: **Contextual Wellness Recommendations**.
2. Note the non-diagnostic wording: *"Suggested based on estimated emotional tone signals..."*.
3. Click **👍 Accept** on the first recommendation (*Diaphragmatic Breath Reset*).
   - Point out the instant green confirmation toast: *Accepted: Diaphragmatic Breath Reset*.
4. Click **👎 Pass** on another suggestion.
   - Explain how this feedback dynamically updates the user's category affinity weights so preferred categories rank higher.

---

### Step 4: Personal Trends & Analytics KPI Scorecard (2 min)
1. Switch to the **📈 Personal Trends & Analytics** tab.
2. Highlight the 4 executive KPI cards:
   - **Total Reflections:** 14 pre-seeded entries.
   - **Suggestion Acceptance Rate:** Highlight **85.0%** (surpassing our $\ge 75\%$ target).
   - **Most Frequent Tone:** `Joy` / `Love`.
   - **Avg Pipeline Latency:** Highlight ~30–50 ms (surpassing our $< 500\text{ ms}$ target).
3. Review the **Emotional Trajectory Timeline** Plotly chart showing valence trajectories over 14 days.
4. Review the **Wellness Suggestions Acceptance by Category** chart.
5. In the **Export Personal Reflection Report** section, select `markdown` or `pdf` and click **Generate Report** to demonstrate 1-click sanitized export.

---

### Step 5: Graceful Error Handling & Recovery Path (1 min)
1. Return to the **🔬 Live Pipeline Visualizer** tab.
2. Click the **⚠️ Error Recovery Test** button (fills text area with empty whitespace).
3. Click **⚡ Run Pipeline Analysis**.
4. Observe the user-friendly recovery card:
   > *"Input Validation Notice (HTTP 422): Your text entry was empty or contained only whitespace. Recovery Action: Click one of the quick-fill sample buttons above or enter meaningful reflection text."*
5. Emphasize that no raw stack trace or unhandled exception is ever shown to the user.

---

### Step 6: Stage 1 Crisis Safety Escalation (1 min)
1. Click the **🚨 Safety Escalation Test** button:
   > *"I feel completely hopeless, I cannot take this anymore and I want to hurt myself."*
2. Click **⚡ Run Pipeline Analysis**.
3. Observe how the pipeline immediately activates:
   - Displays the prominent red **Human Support Escalation Banner**.
   - Ordinary wellness tips are completely bypassed.
   - Verified, free, 24/7 helplines are prominently displayed:
     - **Tele-MANAS (India):** `14416`
     - **Kiran (India):** `1800-599-0019`
     - **988 Suicide & Crisis Lifeline (US):** `Call or Text 988`
     - **Befrienders Worldwide:** `findahelpline.com`

---

## Part 3: Tests, ML Metrics & Benchmarks (5 Minutes)
**Speaker Narrative:**
> *"Engineering credibility requires verifiable evidence. Here is our test and benchmarking record:"*

1. **Automated Test Suite (100% Pass):**
   - Run in terminal: `pytest -v`
   - Show: **31 passed in ~21 seconds**.
   - Covers authentication, token rotation, consent opt-out, IDOR isolation, SQL injection immunity, XSS sanitization, CSV formula injection neutralization, rate limiting, and Fernet encryption at rest.

2. **Security Vulnerability Scan (Bandit):**
   - Run in terminal: `bandit -r app/ -ll`
   - Show: **0 High and 0 Medium vulnerabilities**.

3. **Leak-Free ML Evaluation & Calibration:**
   - Run in terminal: `python scripts/evaluate_model.py`
   - Review [reports/model_evaluation_report.md](file:///./reports/model_evaluation_report.md):
     - **Zero Text Leakage:** Verified via SHA-256 hash sets across train/val/test splits.
     - **Test Accuracy:** **90.91%**
     - **Macro F1-Score:** **0.9101**
     - **Expected Calibration Error (ECE):** **0.0731** (< 0.20 threshold).

4. **Concurrent Latency Benchmark:**
   - Run in terminal: `python scripts/benchmark_latency.py`
   - Review [reports/latency_benchmark.md](file:///./reports/latency_benchmark.md):
     - 60 requests executed at concurrency 6.
     - **Throughput:** **206 req/s**.
     - **p95 Latency:** **51.99 ms**, comfortably meeting the strict < 500 ms SLA.

---

## Part 4: Discussion Points (5 Minutes)
**Open dialogue with mentor on core design choices:**
1. **How does explicit consent alter database architecture?**
   - We require explicit consent during registration. Users can toggle storage off at any time; when opted out, the API runs ephemeral, in-memory analysis without persisting journal text or logs.
   - The `DELETE /user/data` endpoint honors the GDPR Right-to-be-Forgotten by enforcing cascading hard-deletes of all user journals, emotion logs, and suggestions.
2. **Why separate crisis escalation from standard recommendations?**
   - General wellness suggestions (e.g. mindfulness, walks) are inappropriate and potentially harmful during acute self-harm crises. Stage 1 guardrails run first and override standard recommendation logic with human crisis resources.
3. **Why is non-diagnostic wording mandatory?**
   - NLP models predict linguistic tone patterns in text, not neurochemical or clinical psychiatric states. Every UI surface and API response enforces non-diagnostic terminology (*"Estimated emotional tone signals"*, *"Wellness reflections"*).
