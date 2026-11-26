# MoodMentor ML Model Evaluation & Uncertainty Calibration Report

**Generated:** 2026-11-20  
**Engine Mode:** `distilbert`  
**Dataset Size:** 72 samples (Stratified 70/30 split)  
**Zero-Leakage Hash Verification:** **PASSED** (0 text overlap across splits)  

---

## 1. Executive Summary & Key Performance Metrics
| Metric | Value | Target | Status |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 90.9% | $\ge 70.0\%$ | **PASSED** |
| **Macro F1-Score** | 0.9101 | $\ge 0.70$ | **PASSED** |
| **Macro Precision** | 0.9250 | $\ge 0.70$ | **PASSED** |
| **Macro Recall** | 0.9167 | $\ge 0.70$ | **PASSED** |
| **Expected Calibration Error (ECE)** | **0.0731** | $< 0.20$ | **PASSED** |

---

## 2. Per-Class Precision, Recall, and F1 Breakdown
| Emotion Category | Precision | Recall | F1-Score | Support |
| :--- | :--- | :--- | :--- | :--- |
| **Joy** | 1.0000 | 0.7500 | 0.8571 | 4 |
| **Sadness** | 0.8000 | 1.0000 | 0.8889 | 4 |
| **Anger** | 1.0000 | 1.0000 | 1.0000 | 3 |
| **Fear** | 0.7500 | 1.0000 | 0.8571 | 3 |
| **Love** | 1.0000 | 1.0000 | 1.0000 | 4 |
| **Surprise** | 1.0000 | 0.7500 | 0.8571 | 4 |

---

## 3. Reliability & Calibration Analysis (Expected Calibration Error = 0.0731)
A well-calibrated emotion engine ensures that an inference with 80% confidence is accurate roughly 80% of the time.

| Confidence Bin | Sample Count | Observed Accuracy | Mean Confidence | Calibration Gap |
| :--- | :--- | :--- | :--- | :--- |
| 0.80-1.00 | 22 | 0.9091 | 0.9822 | 0.0731 |

---

## 4. Responsible AI & Non-Diagnostic Calibration Guardrails
1. **Probabilistic Nature of Emotions:** Human emotional reflections rarely inhabit a single discrete label. When Shannon entropy exceeds 0.85 or the confidence margin falls below 0.12, MoodMentor explicitly flags the output as *"Mixed / Low-Confidence Signal"*.
2. **Strict Non-Diagnostic Language:** Predictions are styled as *Estimated Emotional Tone Signals* and *Wellness Suggestions*. They are explicitly decoupled from clinical or diagnostic claims.
3. **Stage-1 Safety Guardrail Override:** High model confidence is explicitly bypassed whenever acute distress or self-harm keywords trigger the Human Support Escalation Card.
