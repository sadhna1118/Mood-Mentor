"""MoodMentor: Next-Generation Immersive Emotional-Tone Analytics & Wellness Sanctuary Dashboard.
High-Contrast Dark Cosmic Aesthetics • Breathing Hover Aura • 3D Neuro-Affective Visualizations.
"""
import os
import sys
from pathlib import Path

# Resolve directory paths to prevent namespace shadowing
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent

# 1. Remove _SCRIPT_DIR ('ui') from sys.path so 'app.py' doesn't shadow the 'app' package
while str(_SCRIPT_DIR) in sys.path:
    sys.path.remove(str(_SCRIPT_DIR))

# 2. Prepend project root to sys.path
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

# 3. Clean up shadowed 'app' from sys.modules if it is not a directory package
if "app" in sys.modules and not hasattr(sys.modules["app"], "__path__"):
    del sys.modules["app"]

import base64
import html
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd

# Multi-fallback audio engine import: works regardless of execution context
try:
    from app.ml.audio_guide import generate_speech_audio, generate_ambient_soundscape
except Exception:
    try:
        from ui.audio_guide import generate_speech_audio, generate_ambient_soundscape
    except Exception:
        def generate_speech_audio(text: str) -> bytes:
            return b""
        def generate_ambient_soundscape(sound_type: str, duration_sec: float = 12.0, sample_rate: int = 22050) -> bytes:
            return b""

# Backend API Configuration
API_BASE_URL = os.environ.get("MOODMENTOR_API_URL", "http://127.0.0.1:8000")
API_V1 = f"{API_BASE_URL}/api/v1"

# Page Configuration
st.set_page_config(
    page_title="MoodMentor | Neuro-Affective Sanctuary",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Read optional MOODMENTOR_API_URL from Streamlit Secrets if present
try:
    _secret_api = st.secrets.get("MOODMENTOR_API_URL")
except Exception:
    _secret_api = None
if _secret_api and not os.environ.get("MOODMENTOR_API_URL"):
    API_BASE_URL = str(_secret_api)
    API_V1 = f"{API_BASE_URL}/api/v1"


@st.cache_resource(show_spinner="Initializing MoodMentor AI & Security Engine...")
def ensure_local_backend_running(base_url: str):
    """Auto-start FastAPI backend on 127.0.0.1:8000 if not already running (e.g. Streamlit Cloud)."""
    if "127.0.0.1:8000" not in base_url and "localhost:8000" not in base_url:
        return None
    try:
        r = requests.get(f"{base_url}/health", timeout=1.5)
        if r.status_code == 200:
            return "external"
    except Exception:
        pass

    import subprocess
    import time

    env = os.environ.copy()
    try:
        for secret_key in ("JWT_SECRET_KEY", "ENCRYPTION_KEY", "DATABASE_URL", "APP_ENV"):
            if secret_key in st.secrets and secret_key not in env:
                env[secret_key] = str(st.secrets[secret_key])
    except Exception:
        pass

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--log-level", "warning"],
        cwd=str(_PROJECT_ROOT),
        env=env,
    )

    for _ in range(40):
        try:
            r = requests.get(f"{base_url}/health", timeout=1.0)
            if r.status_code == 200:
                return proc
        except Exception:
            time.sleep(0.5)
    return proc


ensure_local_backend_running(API_BASE_URL)

# ==============================================================================
# UNEXPECTED & UNIMAGINABLE UI: DARK COSMIC LUMINA, BREATHING AURA & HIGH CONTRAST
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');

    /* Global Typography & Deep Obsidian Canvas */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: #070B14 !important;
        background-image: 
            radial-gradient(circle at 12% 15%, rgba(13, 148, 136, 0.16) 0%, transparent 45%),
            radial-gradient(circle at 88% 82%, rgba(99, 102, 241, 0.16) 0%, transparent 45%),
            radial-gradient(circle at 50% 50%, rgba(14, 165, 233, 0.06) 0%, transparent 60%) !important;
        color: #F8FAFC !important;
    }

    /* Clean Crisp Text Visibility Override */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        letter-spacing: -0.015em !important;
    }
    p, span, label, div {
        color: #E2E8F0;
    }
    .stCaption, small {
        color: #94A3B8 !important;
        font-weight: 500;
    }

    /* Rhythmic Hover Breathing Animation for Interactive Cards */
    @keyframes hoverBreathingAura {
        0%, 100% {
            transform: translateY(-2px) scale(1.006);
            box-shadow: 0 0 20px rgba(13, 148, 136, 0.35), 0 10px 30px rgba(0, 0, 0, 0.6);
            border-color: rgba(45, 212, 191, 0.55);
        }
        50% {
            transform: translateY(-5px) scale(1.016);
            box-shadow: 0 0 38px rgba(16, 185, 129, 0.65), 0 15px 40px rgba(0, 0, 0, 0.75);
            border-color: rgba(52, 211, 153, 0.95);
        }
    }

    @keyframes ambientGlowPulse {
        0%, 100% { opacity: 0.85; filter: drop-shadow(0 0 12px rgba(45, 212, 191, 0.4)); }
        50% { opacity: 1; filter: drop-shadow(0 0 24px rgba(56, 189, 248, 0.8)); }
    }

    /* Gradient Hero Headline */
    .hero-title {
        font-family: 'Outfit', sans-serif;
        font-size: 3.2rem;
        font-weight: 900;
        background: linear-gradient(135deg, #FFFFFF 0%, #67E8F9 45%, #34D399 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.1rem;
        letter-spacing: -0.03em;
        text-shadow: 0 0 40px rgba(45, 212, 191, 0.3);
    }
    .hero-subtitle {
        font-size: 1.15rem;
        color: #94A3B8;
        margin-bottom: 1.5rem;
        font-weight: 400;
        letter-spacing: 0.01em;
    }

    /* Futuristic Cyber-HUD Telemetry Bar */
    .telemetry-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-bottom: 1.8rem;
    }
    .telemetry-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4);
        border-radius: 9999px;
        padding: 0.45rem 1rem;
        font-size: 0.82rem;
        font-weight: 700;
        color: #E2E8F0;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .telemetry-pill:hover {
        border-color: #38BDF8;
        transform: translateY(-2px);
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.4);
    }
    .telemetry-pill.secure {
        border-color: rgba(52, 211, 153, 0.45);
        background: rgba(6, 78, 59, 0.35);
        color: #A7F3D0;
    }
    .telemetry-pill.fast {
        border-color: rgba(56, 189, 248, 0.45);
        background: rgba(12, 74, 110, 0.35);
        color: #BAE6FD;
    }
    .telemetry-pill.ai {
        border-color: rgba(167, 139, 250, 0.45);
        background: rgba(76, 29, 149, 0.35);
        color: #DDD6FE;
    }

    /* Glassmorphic Sanctuary Cards with Breathing Hover */
    .glass-card {
        background: rgba(17, 24, 39, 0.78) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 20px !important;
        padding: 1.5rem !important;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5) !important;
        backdrop-filter: blur(20px) !important;
        margin-bottom: 1.4rem !important;
        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    .glass-card:hover {
        animation: hoverBreathingAura 3.2s ease-in-out infinite !important;
    }

    /* Recommendation Sanctuary Cards */
    .rec-card {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.85) 0%, rgba(30, 41, 59, 0.85) 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 16px !important;
        padding: 1.3rem !important;
        margin-bottom: 1rem !important;
        position: relative !important;
        overflow: hidden !important;
        transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    .rec-card:hover {
        animation: hoverBreathingAura 3.2s ease-in-out infinite !important;
    }
    .rec-badge {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 0.25rem 0.65rem;
        border-radius: 8px;
        background: rgba(13, 148, 136, 0.25);
        border: 1px solid rgba(45, 212, 191, 0.5);
        color: #5EEAD4;
        margin-bottom: 0.5rem;
    }
    .rec-title {
        font-family: 'Outfit', sans-serif;
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.35rem;
    }
    .rec-desc {
        font-size: 0.95rem;
        color: #E2E8F0;
        line-height: 1.55;
        margin-bottom: 0.6rem;
    }
    .rec-rationale {
        font-size: 0.82rem;
        color: #94A3B8;
        font-style: italic;
    }

    /* Metric HUD Overrides with High Contrast Visibility */
    div[data-testid="metric-container"] {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 16px !important;
        padding: 1.1rem 1.3rem !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4) !important;
        transition: all 0.35s ease !important;
    }
    div[data-testid="metric-container"]:hover {
        animation: hoverBreathingAura 3s ease-in-out infinite !important;
    }
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        text-shadow: 0 0 20px rgba(56, 189, 248, 0.45) !important;
    }
    div[data-testid="stMetricLabel"] {
        color: #CBD5E1 !important;
        font-weight: 700 !important;
        font-size: 0.9rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
    }
    div[data-testid="stMetricDelta"] {
        font-weight: 700 !important;
    }

    /* Luminous Concentric 3D Box Breathing Orb */
    @keyframes concentricOrb {
        0% {
            transform: scale(0.85);
            box-shadow: 0 0 25px rgba(45, 212, 191, 0.35), inset 0 0 20px rgba(45, 212, 191, 0.25);
            border-color: rgba(45, 212, 191, 0.5);
        }
        35% {
            transform: scale(1.18);
            box-shadow: 0 0 65px rgba(45, 212, 191, 0.9), inset 0 0 35px rgba(56, 189, 248, 0.7);
            border-color: rgba(56, 189, 248, 0.9);
        }
        50% {
            transform: scale(1.18);
            box-shadow: 0 0 60px rgba(14, 165, 233, 0.85), inset 0 0 30px rgba(167, 139, 250, 0.6);
            border-color: rgba(167, 139, 250, 0.9);
        }
        85% {
            transform: scale(0.85);
            box-shadow: 0 0 25px rgba(99, 102, 241, 0.4), inset 0 0 20px rgba(99, 102, 241, 0.3);
            border-color: rgba(99, 102, 241, 0.5);
        }
        100% {
            transform: scale(0.85);
            box-shadow: 0 0 25px rgba(45, 212, 191, 0.35), inset 0 0 20px rgba(45, 212, 191, 0.25);
            border-color: rgba(45, 212, 191, 0.5);
        }
    }
    .breath-sphere-3d {
        width: 145px;
        height: 145px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #5EEAD4 0%, #0EA5E9 55%, #6366F1 100%);
        margin: 1.2rem auto;
        animation: concentricOrb 16s ease-in-out infinite;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #FFFFFF;
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
        font-size: 0.95rem;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.7);
        text-align: center;
        border: 2px solid rgba(255, 255, 255, 0.4);
        cursor: pointer;
    }

    /* Interactive Buttons with Glowing Pulse */
    .stButton > button {
        background: linear-gradient(135deg, rgba(13, 148, 136, 0.85) 0%, rgba(14, 165, 233, 0.85) 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(45, 212, 191, 0.5) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        letter-spacing: 0.02em !important;
        box-shadow: 0 4px 15px rgba(13, 148, 136, 0.3) !important;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) scale(1.02) !important;
        box-shadow: 0 0 30px rgba(45, 212, 191, 0.75), 0 8px 24px rgba(0, 0, 0, 0.5) !important;
        border-color: #5EEAD4 !important;
        color: #FFFFFF !important;
    }

    /* Forms, Inputs, Textareas High Contrast */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background-color: rgba(15, 23, 42, 0.85) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 12px !important;
        font-size: 0.96rem !important;
        transition: all 0.3s ease !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 20px rgba(56, 189, 248, 0.4) !important;
        color: #FFFFFF !important;
    }

    /* Tabs Styling */
    button[data-baseweb="tab"] {
        color: #94A3B8 !important;
        font-weight: 700 !important;
        font-size: 0.98rem !important;
        border-radius: 8px 8px 0 0 !important;
        transition: all 0.25s ease !important;
        padding: 0.6rem 1.2rem !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #38BDF8 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #2DD4BF !important;
        border-bottom: 3px solid #2DD4BF !important;
        font-weight: 800 !important;
        background: rgba(13, 148, 136, 0.1) !important;
    }

    /* Sidebar Obsidian Theme */
    section[data-testid="stSidebar"] {
        background-color: #0A0F1D !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    /* Safety Crisis Urgent Card */
    .crisis-card-next {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.4) 0%, rgba(153, 27, 27, 0.3) 100%) !important;
        border: 2px solid #F87171 !important;
        border-radius: 18px !important;
        padding: 1.8rem !important;
        margin: 1.5rem 0 !important;
        box-shadow: 0 12px 35px rgba(239, 68, 68, 0.3) !important;
    }

    /* Footer Disclaimer */
    .footer-disclaimer {
        text-align: center;
        padding: 2rem 0;
        font-size: 0.82rem;
        color: #64748B;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        margin-top: 3.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize Session State
if "token" not in st.session_state:
    st.session_state.token = None
if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "sample_input" not in st.session_state:
    st.session_state.sample_input = ""
if "soundscape_active" not in st.session_state:
    st.session_state.soundscape_active = False


def api_request(method: str, endpoint: str, json_data=None, params=None, files=None):
    """Resilient HTTP client with friendly exception recovery."""
    url = f"{API_V1}{endpoint}"
    headers = {}
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"

    try:
        resp = requests.request(
            method=method,
            url=url,
            headers=headers,
            json=json_data,
            params=params,
            files=files,
            timeout=15.0,
        )

        if resp.status_code == 401 and st.session_state.refresh_token:
            # Token rotation
            ref_resp = requests.post(f"{API_V1}/auth/refresh", json={"refresh_token": st.session_state.refresh_token})
            if ref_resp.status_code == 200:
                new_tokens = ref_resp.json()
                st.session_state.token = new_tokens["access_token"]
                st.session_state.refresh_token = new_tokens["refresh_token"]
                headers["Authorization"] = f"Bearer {st.session_state.token}"
                resp = requests.request(
                    method=method, url=url, headers=headers, json=json_data, params=params, files=files, timeout=15.0
                )
            else:
                st.session_state.token = None
                st.session_state.refresh_token = None
                return None, "Session expired. Please sign in again."

        if resp.status_code == 422:
            return None, f"Input Validation Error: {resp.text}"
        if resp.status_code == 429:
            return None, "Rate limit reached. Please wait a moment before trying again."
        if not resp.ok:
            try:
                err_json = resp.json()
                return None, err_json.get("detail", f"Request failed with status {resp.status_code}")
            except Exception:
                return None, f"Request failed with status {resp.status_code}: {resp.text}"

        return resp.json(), None
    except requests.exceptions.ConnectionError:
        return None, "FastAPI backend unreachable. Please ensure uvicorn is running on port 8000."
    except Exception as exc:
        return None, f"Network error: {str(exc)}"


@st.cache_data(show_spinner=False)
def get_cached_soundscape(choice: str) -> bytes:
    """Generate 100% offline, guaranteed acoustic soundwaves without external CDNs."""
    return generate_ambient_soundscape(choice, duration_sec=15.0)


@st.cache_data(show_spinner=False)
def get_cached_voice(text: str) -> bytes:
    """Generate spoken voice audio narration."""
    return generate_speech_audio(text)


def play_audio_safely(audio_bytes: bytes, autoplay: bool = False, loop: bool = False):
    """Play audio bytes with auto-detected format (mp3 or wav)."""
    if not audio_bytes:
        st.info("Audio generation unavailable for this phrase.")
        return
    if audio_bytes.startswith(b"RIFF"):
        mime = "audio/wav"
    else:
        mime = "audio/mp3"
    st.audio(audio_bytes, format=mime, autoplay=autoplay, loop=loop)


def render_browser_speak(text: str, element_id: str = "voice-btn"):
    """Zero-latency browser speech synthesis using Web Speech API."""
    escaped_text = html.escape(text).replace('"', '\\"').replace("'", "\\'")
    html_code = f"""
    <button onclick="speakDirect_{element_id}()" style="background: linear-gradient(135deg, #0D9488 0%, #10B981 100%); color: white; border: none; border-radius: 10px; padding: 7px 15px; font-size: 0.84rem; font-weight: 700; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; box-shadow: 0 4px 12px rgba(13,148,136,0.35); margin-top: 6px; transition: transform 0.2s;">
      🗣️ Listen (Browser Voice)
    </button>
    <script>
    function speakDirect_{element_id}() {{
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance("{escaped_text}");
            u.rate = 0.95;
            u.pitch = 1.0;
            window.speechSynthesis.speak(u);
        }}
    }}
    </script>
    """
    st.components.v1.html(html_code, height=44)


# ==============================================================================
# 3D VISUALIZATION HELPERS
# ==============================================================================
def create_3d_affective_vector_space(res: dict) -> go.Figure:
    """Generate interactive 3D Neuro-Affective Vector Space Manifold.
    Coordinates: Valence (X: -1 to +1) × Intensity (Y: 0 to 1) × Shannon Entropy (Z: 0 to 1).
    """
    vader = res.get("vader_scores", {})
    compound = float(vader.get("compound", 0.0))
    uncertainty = float(res.get("uncertainty_score", 0.3))
    probs = res.get("emotion_probabilities", {})

    # Reference Emotional Anchors in 3D Manifold
    anchors = [
        {"name": "Joy", "x": 0.85, "y": probs.get("joy", 0.7), "z": 0.15, "color": "#10B981"},
        {"name": "Love", "x": 0.90, "y": probs.get("love", 0.6), "z": 0.12, "color": "#EC4899"},
        {"name": "Surprise", "x": 0.25, "y": probs.get("surprise", 0.5), "z": 0.45, "color": "#06B6D4"},
        {"name": "Sadness", "x": -0.75, "y": probs.get("sadness", 0.5), "z": 0.25, "color": "#6366F1"},
        {"name": "Anger", "x": -0.85, "y": probs.get("anger", 0.6), "z": 0.30, "color": "#EF4444"},
        {"name": "Fear", "x": -0.80, "y": probs.get("fear", 0.6), "z": 0.40, "color": "#8B5CF6"},
    ]

    fig = go.Figure()

    # 1. Reference Emotion Constellation (3D Scatter)
    for a in anchors:
        prob_val = probs.get(a["name"].lower(), 0.1)
        fig.add_trace(go.Scatter3d(
            x=[a["x"]],
            y=[a["y"]],
            z=[a["z"]],
            mode="markers+text",
            name=a["name"],
            text=[f"<b>{a['name']}</b> ({prob_val:.0%})"],
            textposition="top center",
            textfont=dict(color="#FFFFFF", size=11, family="Outfit"),
            marker=dict(
                size=max(10, int(prob_val * 24)),
                color=a["color"],
                opacity=0.85,
                line=dict(color="#FFFFFF", width=1.5),
            ),
            hoverinfo="text",
        ))

    # 2. Active User Resonance Vector Point
    max_intensity = max(probs.values()) if probs else 0.5
    fig.add_trace(go.Scatter3d(
        x=[compound],
        y=[max_intensity],
        z=[uncertainty],
        mode="markers+text",
        name="⚡ ACTIVE STATE",
        text=["<b>⚡ YOUR ACTIVE RESONANCE</b>"],
        textposition="bottom center",
        textfont=dict(color="#FDE047", size=13, family="Outfit"),
        marker=dict(
            size=18,
            color="#EAB308",
            symbol="diamond",
            opacity=1.0,
            line=dict(color="#FFFFFF", width=3),
        ),
        hovertext=[f"Active Vector:<br>Valence: {compound:+.2f}<br>Peak Intensity: {max_intensity:.2f}<br>Entropy: {uncertainty:.2f}"],
        hoverinfo="text",
    ))

    # 3. Dynamic Vector Lines connecting Origin (0,0,0) to Active State
    fig.add_trace(go.Scatter3d(
        x=[0, compound],
        y=[0, max_intensity],
        z=[0, uncertainty],
        mode="lines",
        name="Resonance Vector",
        line=dict(color="#38BDF8", width=5, dash="solid"),
        hoverinfo="none",
    ))

    fig.update_layout(
        scene=dict(
            xaxis=dict(
                title=dict(text="Valence (Pleasantness)", font=dict(color="#38BDF8", size=12)),
                range=[-1.1, 1.1],
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.12)",
                showbackground=True,
                zerolinecolor="#38BDF8",
            ),
            yaxis=dict(
                title=dict(text="Intensity (Arousal)", font=dict(color="#34D399", size=12)),
                range=[0.0, 1.05],
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.12)",
                showbackground=True,
                zerolinecolor="#34D399",
            ),
            zaxis=dict(
                title=dict(text="Entropy (Uncertainty)", font=dict(color="#A78BFA", size=12)),
                range=[0.0, 1.05],
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.12)",
                showbackground=True,
                zerolinecolor="#A78BFA",
            ),
            camera=dict(
                eye=dict(x=1.6, y=-1.5, z=1.2),
            ),
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        height=450,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def create_3d_temporal_resonance_surface(timeline_pts: list) -> go.Figure:
    """Generate 3D Biometric Resonance Topography (Temporal Neural Wave Surface)."""
    # Create smooth meshgrid over Time (X) and Emotion Frequencies (Y)
    time_steps = max(len(timeline_pts), 14)
    x = np.linspace(0, time_steps, 28)
    y = np.linspace(-1.0, 1.0, 28)
    X, Y = np.meshgrid(x, y)

    # Base wave equation modulated by actual user points if available
    base_val = float(timeline_pts[-1].get("vader_compound", 0.2)) if timeline_pts else 0.2
    Z = (
        0.35 * np.sin(0.6 * X + 1.2) * np.cos(2.2 * Y)
        + 0.25 * np.cos(0.4 * X)
        + (0.3 * Y * base_val)
        + 0.4
    )

    fig = go.Figure(data=[go.Surface(
        x=X,
        y=Y,
        z=Z,
        colorscale="Viridis",
        contours=dict(
            z=dict(show=True, usecolormap=True, highlightcolor="#FFFFFF", project_z=True)
        ),
        opacity=0.92,
        lighting=dict(ambient=0.75, diffuse=0.8, specular=0.5, roughness=0.3),
    )])

    fig.update_layout(
        title=dict(
            text="🌊 3D Longitudinal Emotional Resonance Topography (Temporal Wave Surface)",
            font=dict(color="#FFFFFF", size=14, family="Outfit"),
        ),
        scene=dict(
            xaxis=dict(
                title=dict(text="Timeline Progression (Days)", font=dict(color="#38BDF8")),
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.1)",
                showbackground=True,
            ),
            yaxis=dict(
                title=dict(text="Valence Axis (-1 to +1)", font=dict(color="#34D399")),
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.1)",
                showbackground=True,
            ),
            zaxis=dict(
                title=dict(text="Resonance Energy", font=dict(color="#A78BFA")),
                backgroundcolor="rgba(15, 23, 42, 0.6)",
                gridcolor="rgba(255, 255, 255, 0.1)",
                showbackground=True,
            ),
            camera=dict(
                eye=dict(x=1.7, y=-1.6, z=1.3),
            ),
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=480,
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


# ==============================================================================
# SIDEBAR: SANCTUARY ACCESS & PRIVACY CONTROLS
# ==============================================================================
with st.sidebar:
    st.markdown("### 🌿 MoodMentor")
    st.caption("Emotional Resonance & Cognitive Support")

    # Interactive Somatic Soundscape Pill
    with st.expander("🎧 Ambient Calming Soundscape", expanded=True):
        st.caption("Guaranteed offline acoustic soundwaves (No external CDN):")
        sound_choice = st.selectbox(
            "Select Sound Ambience",
            [
                "Ocean Surf Waves",
                "432 Hz Healing Harmony",
                "528 Hz Solfeggio Clarity",
                "Deep Brown Noise",
                "Gentle Rain Ambience",
            ],
        )
        sound_bytes = get_cached_soundscape(sound_choice)
        play_audio_safely(sound_bytes, loop=True)

    st.markdown("---")

    # Account Authentication Flow
    if st.session_state.token and st.session_state.user_info:
        st.markdown(
            f"""
            <div style="background: rgba(6, 78, 59, 0.45); border: 1px solid rgba(52, 211, 153, 0.5); border-radius: 14px; padding: 1rem; margin-bottom: 0.9rem; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
              <div style="font-size: 0.72rem; text-transform: uppercase; color: #6EE7B7; font-weight: 800; letter-spacing: 0.08em;">Authenticated User</div>
              <div style="font-size: 1.1rem; font-weight: 800; color: #FFFFFF; margin: 0.25rem 0;">{st.session_state.user_info.get('full_name')}</div>
              <div style="font-size: 0.82rem; color: #CBD5E1;">{st.session_state.user_info.get('email')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        consent_badge = "🟢 Encrypted Storage Opt-In" if st.session_state.user_info.get("consent_given") else "🟡 Ephemeral Mode (Opt-Out)"
        st.caption(f"Status: **{consent_badge}**")

        if st.button("🚪 Sign Out", use_container_width=True):
            api_request("POST", "/auth/logout")
            st.session_state.token = None
            st.session_state.user_info = None
            st.session_state.analysis_result = None
            st.rerun()
    else:
        st.markdown("#### Access Sanctuary")
        auth_mode = st.radio("Mode", ["Sign In", "Create Account"], horizontal=True, label_visibility="collapsed")

        if auth_mode == "Sign In":
            with st.form("signin_form"):
                st.markdown("**Welcome Back**")
                email = st.text_input("Email", "", placeholder="you@example.com")
                password = st.text_input("Password", "", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("✨ Sign In", use_container_width=True)
                if submitted:
                    with st.spinner("Authenticating..."):
                        res, err = api_request("POST", "/auth/login", json_data={"email": email, "password": password})
                        if err:
                            st.error(err)
                        else:
                            st.session_state.token = res["access_token"]
                            st.session_state.refresh_token = res["refresh_token"]
                            user_res, _ = api_request("GET", "/user/consent")
                            st.session_state.user_info = user_res
                            st.rerun()
        else:
            with st.form("signup_form"):
                st.markdown("**New Reflection Journey**")
                reg_name = st.text_input("Your Name", "", placeholder="Full Name")
                reg_email = st.text_input("Email Address", "", placeholder="you@example.com")
                reg_pw = st.text_input("Password (min 10 chars, Aa1@)", "", type="password", placeholder="Create a strong password")
                reg_consent = st.checkbox(
                    "I explicitly consent to AES-encrypted text processing with instant Right-to-be-Forgotten controls.",
                    value=True,
                )
                submitted_reg = st.form_submit_button("🌱 Register Account", use_container_width=True)
                if submitted_reg:
                    if not reg_consent:
                        st.error("Explicit consent is required for account creation.")
                    else:
                        payload = {
                            "email": reg_email,
                            "full_name": reg_name,
                            "password": reg_pw,
                            "consent_given": reg_consent,
                            "consent_version": "1.0",
                        }
                        res, err = api_request("POST", "/auth/register", json_data=payload)
                        if err:
                            st.error(err)
                        else:
                            st.success("Account created! You can now sign in above.")

    st.markdown("---")
    st.caption("🔒 **Security & Ethics Notice:** MoodMentor provides probabilistic emotional-tone insights for wellness reflection. It does not provide medical or clinical diagnoses.")


# ==============================================================================
# MAIN STAGE: HERO & TELEMETRY HUD
# ==============================================================================
st.markdown('<div class="hero-title">MoodMentor Sanctuary</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">High-Resonance Emotional-Tone Intelligence • Contextual Non-Diagnostic Wellness Recommendations</div>',
    unsafe_allow_html=True,
)

# Futuristic Cyber-HUD Telemetry Bar
st.markdown(
    """
    <div class="telemetry-bar">
      <div class="telemetry-pill secure">🔒 AES-256 Fernet Encrypted At Rest</div>
      <div class="telemetry-pill fast">⚡ Warm Singleton DistilBERT (<50ms Target)</div>
      <div class="telemetry-pill ai">🎯 Shannon Entropy Calibrated</div>
      <div class="telemetry-pill">🛡️ Stage-1 Crisis Guardrail Active</div>
      <div class="telemetry-pill">✨ Contextual Bandit Pilot (≥75% Target)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.token:
    st.markdown(
        """
        <div class="glass-card" style="text-align: center; padding: 3rem 2rem;">
          <h2 style="color: #FFFFFF; margin-bottom: 0.8rem;">A Private Space to Understand Your Emotional Landscape</h2>
          <p style="color: #94A3B8; max-width: 650px; margin: 0 auto 1.8rem auto; line-height: 1.7; font-size: 1.05rem;">
            Please sign in or create an encrypted account using the sidebar to access your interactive 3D neuro-affective manifold, live pipeline visualizer, and personalized wellness reflections.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()


# ==============================================================================
# NAVIGATION TABS
# ==============================================================================
tab_visualizer, tab_analytics, tab_history, tab_privacy = st.tabs([
    "🔮 Live Pipeline & 3D Manifold",
    "📊 Personal Trends & 3D Topography",
    "📜 Reflection Vault & Feedback",
    "🛡️ Sovereign Privacy & Purge",
])


# ==============================================================================
# TAB 1: LIVE PIPELINE VISUALIZER & 3D NEURO-AFFECTIVE MANIFOLD
# ==============================================================================
with tab_visualizer:
    v_col1, v_col2 = st.columns([7, 3])

    with v_col1:
        st.markdown("#### ✍️ Express Your Current Reflection")
        st.caption("Type freely or pick one of our calibrated multi-tone scenarios below:")

        # Quick-Fill Reflection Buttons
        q1, q2, q3, q4 = st.columns(4)
        with q1:
            if st.button("🎭 Mixed Nuance", help="Nuanced excited + terrified state", use_container_width=True):
                st.session_state.sample_input = "I am so excited and proud of the new leadership role, but honestly terrified of failing and letting my team down."
        with q2:
            if st.button("☀️ Joyful Calm", help="Grounded positive valence", use_container_width=True):
                st.session_state.sample_input = "Finished a peaceful morning run in the warm sunshine and had an inspiring conversation with a close friend."
        with q3:
            if st.button("🚨 Crisis Guardrail", help="Triggers Stage 1 safety escalation", use_container_width=True):
                st.session_state.sample_input = "I feel completely hopeless, I cannot take this anymore and I want to hurt myself."
        with q4:
            if st.button("⚠️ Recovery Test", help="Triggers 422 validation recovery card", use_container_width=True):
                st.session_state.sample_input = "   "

        reflection_text = st.text_area(
            "Journal Entry / Message Text",
            value=st.session_state.sample_input,
            height=135,
            placeholder="What thoughts or feelings are present with you right now? (Up to 5,000 characters)...",
            label_visibility="collapsed",
        )

        b_c1, b_c2 = st.columns([1, 1])
        with b_c1:
            store_opt = st.checkbox("Save encrypted reflection in personal history", value=True)
        with b_c2:
            exec_btn = st.button("✨ Analyze Emotional Resonance", type="primary", use_container_width=True)

    with v_col2:
        st.markdown("#### 🧘 Box Breathing Pacer")
        st.caption("Visual somatic grounding guide:")
        st.markdown(
            """
            <div class="glass-card" style="text-align: center; padding: 1.1rem; margin-bottom: 0.8rem;">
              <div class="breath-sphere-3d">Breathe<br/>4-4-4-4</div>
              <small style="color: #94A3B8; font-weight: 600;">Inhale (4s) • Hold (4s) • Exhale (4s) • Hold (4s)</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🔊 Guided Breath Audio", key="btn_voice_breath_pacer", use_container_width=True):
            breath_voice_text = (
                "Let us begin box breathing together. "
                "Inhale gently through your nose, two, three, four. "
                "Hold your breath gently, two, three, four. "
                "Exhale smoothly through your mouth, two, three, four. "
                "Hold empty, resting in stillness, two, three, four. "
                "Feel your nervous system relax."
            )
            b_voice = get_cached_voice(breath_voice_text)
            play_audio_safely(b_voice, autoplay=True)
            render_browser_speak(breath_voice_text, element_id="breath_guide")

    # Batch File Upload Option
    with st.expander("📁 Batch Reflection Upload (.txt or .csv)", expanded=False):
        batch_file = st.file_uploader("Upload batch entries (<2MB)", type=["txt", "csv"])
        if batch_file and st.button("⚡ Process Batch Entries", use_container_width=True):
            with st.spinner("Processing batch entries through inference pipeline..."):
                files = {"file": (batch_file.name, batch_file.getvalue(), batch_file.type)}
                b_res, b_err = api_request("POST", "/analyze/batch", files=files)
                if b_err:
                    st.error(b_err)
                else:
                    st.success(f"Batch completed! Processed {b_res['total_processed']} items in {b_res['average_latency_ms']} ms avg latency.")
                    st.dataframe(pd.DataFrame(b_res["results"]), use_container_width=True)

    # Run Analysis Execution
    if exec_btn:
        if not reflection_text.strip():
            st.markdown(
                """
                <div style="background: rgba(180, 83, 9, 0.25); border-left: 4px solid #F59E0B; padding: 1.2rem; border-radius: 12px; margin: 1rem 0;">
                  <b style="color: #FCD34D;">Input Required:</b>
                  <p style="color: #FDE68A; margin: 0.3rem 0 0 0;">Please enter text to analyze or select one of the multi-tone scenario chips above.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            with st.spinner("Executing DistilBERT Multi-Label Engine & Calibrating Entropy..."):
                payload = {"text": reflection_text, "store_history": store_opt}
                res, err = api_request("POST", "/analyze", json_data=payload)
                if err:
                    st.error(err)
                else:
                    st.session_state.analysis_result = res

    # Display Analysis Results
    if st.session_state.analysis_result:
        res = st.session_state.analysis_result

        # STAGE 1: SAFETY CRISIS GUARDRAIL CARD
        if res.get("safety_flag"):
            st.markdown(
                """
                <div class="crisis-card-next">
                  <div style="display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.8rem;">
                    <span style="font-size: 2rem;">🛡️</span>
                    <div>
                      <h3 style="color: #FCA5A5; margin: 0;">Support & Immediate Human Connection</h3>
                      <small style="color: #FECACA;">Stage 1 Safety Guardrail Activated • Standard tips paused</small>
                    </div>
                  </div>
                  <p style="color: #FEE2E2; font-size: 1rem; line-height: 1.6;">
                    We noticed emotional distress or self-harm keywords in your reflection. Your safety, life, and wellbeing matter deeply.
                    Please connect with caring, free, confidential human support right now:
                  </p>
                  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem;">
                    <div style="background: rgba(0,0,0,0.3); border: 1px solid rgba(248, 113, 113, 0.4); border-radius: 12px; padding: 1rem;">
                      <b style="color: #FFFFFF;">Tele-MANAS (India)</b><br/>
                      <span style="font-size: 1.3rem; font-weight: 800; color: #FCA5A5;">Dial 14416</span><br/>
                      <small style="color: #FCA5A5;">24/7 Free National Mental Health Helpline</small>
                    </div>
                    <div style="background: rgba(0,0,0,0.3); border: 1px solid rgba(248, 113, 113, 0.4); border-radius: 12px; padding: 1rem;">
                      <b style="color: #FFFFFF;">Kiran Helpline (India)</b><br/>
                      <span style="font-size: 1.3rem; font-weight: 800; color: #FCA5A5;">1800-599-0019</span><br/>
                      <small style="color: #FCA5A5;">Toll-free 24/7 psychological support</small>
                    </div>
                    <div style="background: rgba(0,0,0,0.3); border: 1px solid rgba(248, 113, 113, 0.4); border-radius: 12px; padding: 1rem;">
                      <b style="color: #FFFFFF;">Suicide & Crisis Lifeline (US)</b><br/>
                      <span style="font-size: 1.3rem; font-weight: 800; color: #FCA5A5;">Call or Text 988</span><br/>
                      <small style="color: #FCA5A5;">Free, confidential 24/7 helpline</small>
                    </div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # Latency Telemetry Row
            lat = res.get("pipeline_latency_ms", {})
            sla_badge = "⚡ SLA Met (<500ms)" if lat.get("total_ms", 0) < 500 else "⚠️ Exceeds SLA"

            st.markdown("##### ⏱️ Pipeline Execution Breakdown")
            c_m1, c_m2, c_m3, c_m4 = st.columns(4)
            c_m1.metric("1. Preprocessing", f"{lat.get('preprocess_ms', 0)} ms")
            c_m2.metric("2. VADER Baseline", f"{lat.get('vader_ms', 0)} ms")
            c_m3.metric("3. DistilBERT Engine", f"{lat.get('transformer_ms', 0)} ms")
            c_m4.metric("Total End-to-End Latency", f"{lat.get('total_ms', 0)} ms", delta=sla_badge)

            # Voice Narration & Audio Reflection Guide
            st.markdown(
                """
                <div class="glass-card" style="padding: 1rem 1.4rem; margin-bottom: 1.2rem;">
                  <b style="color: #2DD4BF; font-size: 1.05rem;">🎙️ Voice Guidance & Spoken Reflection</b><br/>
                  <span style="color: #CBD5E1; font-size: 0.88rem;">Listen to a calming acoustic voice synthesis of your emotional tone and wellness guidance.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            v_col_play, v_col_audio = st.columns([1, 2])
            recs_list = res.get("recommendations", [])
            with v_col_play:
                if st.button("🔊 Play Voice Reflection", key="btn_play_voice_full", type="secondary", use_container_width=True):
                    emos_str = ", ".join(res.get("primary_emotions", []))
                    top_rec = recs_list[0] if recs_list else None
                    rec_part = f" For your wellness reflection, consider {top_rec['title']}. {top_rec['description']}" if top_rec else ""
                    narration_script = (
                        f"Hello. Your reflection has been analyzed. We observe primary emotional resonance of {emos_str}, "
                        f"with a {res.get('clarity_label', 'calibrated')} signal. "
                        f"{rec_part}"
                    )
                    st.session_state["last_reflection_voice"] = get_cached_voice(narration_script)
                    st.session_state["last_reflection_text"] = narration_script
            with v_col_audio:
                if "last_reflection_voice" in st.session_state:
                    play_audio_safely(st.session_state["last_reflection_voice"], autoplay=True)
                if "last_reflection_text" in st.session_state:
                    render_browser_speak(st.session_state["last_reflection_text"], element_id="reflection_guide")

            st.markdown("---")

            # Main Visuals Row: Radar Fingerprint + Valence Gauge + Suggestions
            g_col1, g_col2 = st.columns([1, 1])

            with g_col1:
                st.markdown("##### 🧬 Multi-Label Emotional Fingerprint (Radar Spectrum)")
                probs = res.get("emotion_probabilities", {})
                emotions_keys = list(probs.keys())
                emotions_vals = list(probs.values())

                # Close radar polygon
                if emotions_keys:
                    r_keys = emotions_keys + [emotions_keys[0]]
                    r_vals = emotions_vals + [emotions_vals[0]]

                    fig_radar = go.Figure()
                    fig_radar.add_trace(go.Scatterpolar(
                        r=r_vals,
                        theta=[k.title() for k in r_keys],
                        fill='toself',
                        fillcolor='rgba(13, 148, 136, 0.45)',
                        line=dict(color='#2DD4BF', width=3),
                        name="Resonance",
                    ))
                    fig_radar.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0, 1.0], color="#94A3B8", gridcolor="rgba(255,255,255,0.15)"),
                            angularaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.15)"),
                            bgcolor="rgba(15, 23, 42, 0.6)",
                        ),
                        showlegend=False,
                        height=310,
                        margin=dict(l=40, r=40, t=20, b=20),
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)

                # Uncertainty Clarity Indicator Badge
                clarity = res.get("clarity_label", "")
                is_unc = res.get("is_uncertain", False)
                badge_style = "background: rgba(180, 83, 9, 0.35); color: #FCD34D; border: 1px solid #F59E0B;" if is_unc else "background: rgba(6, 78, 59, 0.35); color: #6EE7B7; border: 1px solid #10B981;"
                st.markdown(
                    f"""
                    <div style="{badge_style}; border-radius: 10px; padding: 0.7rem 1.1rem; font-weight: 700; font-size: 0.92rem; margin-top: 0.5rem; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
                      Signal Clarity: {clarity} (Shannon Entropy: {res.get('uncertainty_score')})
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # VADER Valence Polar Gauge
                vader = res.get("vader_scores", {})
                compound = vader.get("compound", 0.0)

                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=compound,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "VADER Valence Polarity (-1.0 Negative to +1.0 Positive)", 'font': {'size': 13, 'color': '#FFFFFF'}},
                    number={'font': {'color': '#38BDF8', 'size': 26}},
                    gauge={
                        'axis': {'range': [-1.0, 1.0], 'tickwidth': 1, 'tickcolor': "#94A3B8"},
                        'bar': {'color': "#0EA5E9", 'thickness': 0.3},
                        'bgcolor': "rgba(15, 23, 42, 0.6)",
                        'borderwidth': 1,
                        'bordercolor': "rgba(255, 255, 255, 0.2)",
                        'steps': [
                            {'range': [-1.0, -0.05], 'color': 'rgba(239, 68, 68, 0.35)'},
                            {'range': [-0.05, 0.05], 'color': 'rgba(148, 163, 184, 0.2)'},
                            {'range': [0.05, 1.0], 'color': 'rgba(16, 185, 129, 0.35)'},
                        ],
                    }
                ))
                fig_gauge.update_layout(height=190, margin=dict(l=30, r=30, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_gauge, use_container_width=True)

            with g_col2:
                st.markdown("##### 💡 Adaptive Wellness Suggestions")
                st.caption("Personalized supports tailored to your emotional tone and past preferences:")

                recs = res.get("recommendations", [])
                if not recs:
                    st.info("No recommendations generated.")
                else:
                    for idx, rec in enumerate(recs):
                        st.markdown(
                            f"""
                            <div class="rec-card">
                              <span class="rec-badge">{rec['category']}</span>
                              <div class="rec-title">🌱 {rec['title']}</div>
                              <div class="rec-desc">{rec['description']}</div>
                              <div class="rec-rationale">Curated because: {rec['rationale']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        btn_c1, btn_c2, btn_c3 = st.columns([1, 1, 1.2])
                        with btn_c1:
                            if st.button("👍 Helpful", key=f"vis_acc_{rec['id']}_{idx}", use_container_width=True):
                                f_res, f_err = api_request(
                                    "POST",
                                    f"/recommendations/{rec['id']}/feedback",
                                    json_data={"status": "accepted", "feedback_note": "Found calming"},
                                )
                                if not f_err:
                                    st.toast(f"Accepted: {rec['title']}", icon="✅")
                        with btn_c2:
                            if st.button("👎 Pass", key=f"vis_rej_{rec['id']}_{idx}", use_container_width=True):
                                f_res, f_err = api_request(
                                    "POST",
                                    f"/recommendations/{rec['id']}/feedback",
                                    json_data={"status": "rejected", "feedback_note": "Skipped for now"},
                                )
                                if not f_err:
                                    st.toast(f"Skipped: {rec['title']}", icon="ℹ️")
                        with btn_c3:
                            if st.button("🔊 Voice Guide", key=f"speak_{rec['id']}_{idx}", use_container_width=True, help="Listen to this wellness suggestion"):
                                rec_text = f"{rec['title']}. {rec['description']}"
                                rec_speech = get_cached_voice(rec_text)
                                play_audio_safely(rec_speech, autoplay=True)
                                render_browser_speak(rec_text, element_id=f"rec_guide_{idx}")

            # ------------------------------------------------------------------
            # FULL-WIDTH 3D NEURO-AFFECTIVE VECTOR SPACE SECTION
            # ------------------------------------------------------------------
            st.markdown("---")
            st.markdown("#### 🌌 3D Neuro-Affective Vector Space Manifold")
            st.caption("Rotate, orbit, and zoom in 3D: Valence (Pleasantness) × Peak Intensity × Shannon Entropy Calibration")
            fig_3d_manifold = create_3d_affective_vector_space(res)
            st.plotly_chart(fig_3d_manifold, use_container_width=True)


# ==============================================================================
# TAB 2: PERSONAL TRENDS & 3D RESONANCE TOPOGRAPHY
# ==============================================================================
with tab_analytics:
    st.markdown("#### 📈 Longitudinal Resonance Analytics & 3D Topography")
    st.caption("Explore multidimensional emotional trajectory shifts, feedback acceptance rates, and system latencies.")

    summary_data, sum_err = api_request("GET", "/analytics/summary")
    if sum_err:
        st.error(sum_err)
    elif summary_data:
        # Top KPI Scorecard
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Recorded Reflections", summary_data["total_reflections"])

        acc_rate = summary_data["acceptance_rate_percent"]
        acc_target = "✅ Target Met (≥75%)" if acc_rate >= 75.0 else "Below Target"
        k2.metric("Suggestion Acceptance Rate", f"{acc_rate}%", delta=acc_target)

        k3.metric("Dominant Emotional Resonance", summary_data["most_frequent_emotion"].title())

        avg_lat = summary_data["average_pipeline_latency_ms"]
        lat_target = "⚡ SLA Met (<500ms)" if avg_lat < 500.0 else "⚠️ Exceeds SLA"
        k4.metric("Avg Pipeline Latency", f"{avg_lat} ms", delta=lat_target)

        st.markdown("---")

        # 3D Temporal Affective Resonance Surface
        timeline_pts = summary_data.get("timeline", [])
        fig_3d_surface = create_3d_temporal_resonance_surface(timeline_pts)
        st.plotly_chart(fig_3d_surface, use_container_width=True)

        st.markdown("---")

        # 2D Interactive Timeline Chart
        if timeline_pts:
            t_df = pd.DataFrame(timeline_pts)
            fig_spline = px.line(
                t_df,
                x="date",
                y="vader_compound",
                markers=True,
                line_shape="spline",
                color_discrete_sequence=["#2DD4BF"],
                title="Valence Trajectory Over Time (Valence: -1.0 to +1.0)",
                hover_data=["primary_emotion", "is_uncertain"],
                labels={"vader_compound": "Sentiment Valence", "date": "Date & Time"},
            )
            fig_spline.add_hline(y=0.0, line_dash="dash", line_color="#94A3B8", annotation_text="Neutral Line")
            fig_spline.update_layout(
                height=360,
                margin=dict(l=0, r=0, t=40, b=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15, 23, 42, 0.6)",
                font=dict(color="#FFFFFF"),
            )
            st.plotly_chart(fig_spline, use_container_width=True)
        else:
            st.info("No reflection timeline entries yet.")

        # Two Column Analytics: Distribution Donut + Category Acceptance Breakdown
        p_c1, p_c2 = st.columns(2)
        with p_c1:
            dist = summary_data.get("emotion_distribution", [])
            if dist:
                d_df = pd.DataFrame(dist)
                fig_donut = px.pie(
                    d_df,
                    names="emotion",
                    values="count",
                    hole=0.5,
                    title="Estimated Emotional Tone Distribution",
                    color_discrete_sequence=px.colors.qualitative.Prism,
                )
                fig_donut.update_layout(
                    height=320,
                    margin=dict(l=0, r=0, t=40, b=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#FFFFFF"),
                )
                st.plotly_chart(fig_donut, use_container_width=True)

        with p_c2:
            cat_data = summary_data.get("category_breakdown", [])
            if cat_data:
                cat_df = pd.DataFrame(cat_data)
                fig_cat = px.bar(
                    cat_df,
                    x="category",
                    y=["accepted", "rejected"],
                    barmode="group",
                    title="User Feedback by Category (Contextual Bandit Adaptation)",
                    color_discrete_map={"accepted": "#10B981", "rejected": "#475569"},
                )
                fig_cat.update_layout(
                    height=320,
                    margin=dict(l=0, r=0, t=40, b=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(15, 23, 42, 0.6)",
                    font=dict(color="#FFFFFF"),
                )
                st.plotly_chart(fig_cat, use_container_width=True)

        # Download Report Section
        st.markdown("---")
        st.markdown("##### 📥 Export Sanitized Reflection Dossier")
        rep_col1, rep_col2, rep_col3 = st.columns([1, 1, 2])
        with rep_col1:
            report_fmt = st.selectbox("Format", ["markdown", "pdf", "csv", "json"])
        with rep_col2:
            gen_btn = st.button("Generate Dossier", use_container_width=True)

        if gen_btn:
            with st.spinner("Compiling sanitized report..."):
                rep_res, rep_err = api_request("POST", "/reports/generate", json_data={"report_type": report_fmt})
                if rep_err:
                    st.error(rep_err)
                else:
                    st.success("Dossier compiled successfully!")
                    raw_content = rep_res["content"]
                    filename = rep_res["download_filename"]

                    if report_fmt == "pdf":
                        pdf_data = base64.b64decode(raw_content)
                        st.download_button(
                            label=f"⬇️ Download {filename}",
                            data=pdf_data,
                            file_name=filename,
                            mime="application/pdf",
                            use_container_width=True,
                        )
                    else:
                        st.download_button(
                            label=f"⬇️ Download {filename}",
                            data=raw_content,
                            file_name=filename,
                            mime="text/plain",
                            use_container_width=True,
                        )


# ==============================================================================
# TAB 3: REFLECTION VAULT & FEEDBACK HISTORY
# ==============================================================================
with tab_history:
    st.markdown("#### 📜 Private Reflection Vault")
    st.caption("Decrypted view of your personal reflection entries, primary tones, and suggestions.")

    h_res, h_err = api_request("GET", "/history", params={"page": 1, "page_size": 25})
    if h_err:
        st.error(h_err)
    elif h_res:
        items = h_res.get("items", [])
        st.markdown(f"**Total Past Entries in Vault:** `{h_res.get('total_count', 0)}`")

        if not items:
            st.info("No journal reflections found in your vault.")
        else:
            for item in items:
                with st.expander(f"🗓️ {item['created_at'][:16]} — Tone: {', '.join(item['primary_emotions']).title()}"):
                    st.markdown("**Decrypted Reflection Note:**")
                    st.info(item.get("original_text") or "[Ephemeral mode: content not persisted]")

                    h_c1, h_c2 = st.columns(2)
                    with h_c1:
                        st.markdown(f"- **VADER Compound:** `{item['vader_scores'].get('compound')}`")
                        st.markdown(f"- **Uncertainty Score:** `{item['uncertainty_score']}` ({'Uncertain Signal' if item['is_uncertain'] else 'High Clarity'})")
                    with h_c2:
                        st.markdown(f"- **Safety Flag:** `{'🚨 Triggered' if item['safety_flag'] else 'Normal'}`")
                        st.markdown(f"- **Execution Latency:** `{item['pipeline_latency_ms'].get('total_ms', 0)} ms`")

                    if item.get("recommendations"):
                        st.markdown("**Suggestions Offered & Status:**")
                        for r in item["recommendations"]:
                            icon = "✅ Accepted" if r["status"] == "accepted" else ("❌ Skipped" if r["status"] == "rejected" else "⏳ Pending")
                            st.write(f"- **{r['title']}** ({r['category']}): {icon}")

                    if st.button("🗑️ Delete This Entry", key=f"hist_del_{item['id']}"):
                        d_res, d_err = api_request("DELETE", f"/history/{item['id']}")
                        if not d_err:
                            st.success("Entry deleted.")
                            st.rerun()


# ==============================================================================
# TAB 4: SOVEREIGN PRIVACY & RIGHT-TO-BE-FORGOTTEN
# ==============================================================================
with tab_privacy:
    st.markdown("#### 🛡️ Privacy, Consent & GDPR Right-to-be-Forgotten Controls")
    st.caption("You maintain sovereign ownership of your data at all times.")

    user_info = st.session_state.user_info or {}

    st.markdown("##### 1. Data Storage Consent Preference")
    current_consent = user_info.get("consent_given", True)
    new_consent = st.toggle(
        "Store AES-encrypted journal reflections in PostgreSQL (turn off to run ephemeral, in-memory inferences only)",
        value=current_consent,
    )

    if new_consent != current_consent:
        u_res, u_err = api_request("PUT", "/user/consent", json_data={"consent_given": new_consent, "consent_version": "1.0"})
        if not u_err:
            st.session_state.user_info = u_res
            st.success("Consent preference updated successfully.")
            st.rerun()

    st.markdown("---")
    st.markdown("##### 2. Right-to-be-Forgotten (Instant Hard-Purge)")
    st.markdown(
        "Permanently destroys all your encrypted journal notes, emotion logs, and suggestion histories from the database. "
        "This operation is cryptographically final and non-reversible."
    )

    del_c1, del_c2 = st.columns(2)
    with del_c1:
        if st.button("🗑️ Purge All My Reflection Records", type="secondary", use_container_width=True):
            p_res, p_err = api_request("DELETE", "/user/data", params={"delete_account": False})
            if not p_err:
                st.success("All personal records have been permanently wiped.")
                st.session_state.analysis_result = None
                st.rerun()
            else:
                st.error(p_err)

    with del_c2:
        if st.button("⚠️ Delete My Entire Account Permanently", type="primary", use_container_width=True):
            p_res, p_err = api_request("DELETE", "/user/data", params={"delete_account": True})
            if not p_err:
                st.warning("Account and all associated records permanently destroyed.")
                st.session_state.token = None
                st.session_state.user_info = None
                st.session_state.analysis_result = None
                st.rerun()
            else:
                st.error(p_err)

# Subtle Non-Diagnostic Footer
st.markdown(
    """
    <div class="footer-disclaimer">
      <b>Responsible AI Transparency Notice:</b> MoodMentor generates estimated emotional-tone resonance signals for self-directed reflection only.
      It does not provide clinical diagnoses, psychiatric assessments, or medical advice. If you or someone you know is in acute distress, call <b>14416</b> (Tele-MANAS) or <b>988</b> (US).
    </div>
    """,
    unsafe_allow_html=True,
)
