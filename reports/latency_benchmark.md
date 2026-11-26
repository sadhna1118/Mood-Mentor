# MoodMentor Concurrent Latency Benchmark Report

**Date of Execution:** 2026-11-20  
**Endpoint Target:** `POST /api/v1/analyze` (Full Pipeline: Preprocess + VADER + Emotion Engine + Recommender)  
**Total Requests:** 60  
**Concurrency Level:** 6 concurrent workers  
**SLA Criterion:** Real p95 latency strictly **< 500 ms**  

---

## 1. Latency Percentiles & Throughput Scorecard
| Metric | Measured Value | SLA Target | Status |
| :--- | :--- | :--- | :--- |
| **Throughput (RPS)** | **298.68 req/s** | - | Operational |
| **p50 (Median)** | **19.82 ms** | $< 250\text{ ms}$ | **PASSED** |
| **p90 Latency** | **21.90 ms** | $< 400\text{ ms}$ | **PASSED** |
| **p95 Latency** | **22.52 ms** | **$< 500\text{ ms}$** | **PASSED (SLA MET)** |
| **p99 Latency** | **23.08 ms** | $< 750\text{ ms}$ | **PASSED** |
| **Min Latency** | **11.44 ms** | - | - |
| **Max Latency** | **23.67 ms** | - | - |

---

## 2. Engineering Optimizations Driving Low Latency
1. **Warm Singleton Lifecycle:** The emotion model is loaded once into memory during FastAPI startup lifespan, eliminating per-request loading overhead.
2. **Inference Mode & Vectorized Preprocessing:** Uses `torch.inference_mode()` on CPU with LRU caching for repeated phrases.
3. **Decoupled Database Async Transactions:** Asynchronous SQLAlchemy session management prevents blocking the ASGI event loop during read/write cycles.
