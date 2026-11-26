"""MoodMentor Voice & Ambient Audio Engine: Text-to-Speech narration and local soundscape synthesis."""
import io
import wave
import logging
import numpy as np

logger = logging.getLogger("moodmentor.audio")


def generate_speech_audio(text: str) -> bytes:
    """Generate spoken voice audio narration using gTTS, with fallback to harmonic chime."""
    if not text:
        return b""
    try:
        from gtts import gTTS
        clean_text = text.replace("*", "").replace("#", "").strip()[:600]
        tts = gTTS(text=clean_text, lang="en", tld="com", slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        return buf.getvalue()
    except Exception as exc:
        logger.warning("gTTS generation error (%s). Synthesizing soothing acoustic tone fallback.", exc)
        return generate_ambient_soundscape("432 Hz Healing Harmony", duration_sec=4.0)


def generate_ambient_soundscape(sound_type: str, duration_sec: float = 12.0, sample_rate: int = 22050) -> bytes:
    """Generate 100% offline, guaranteed high-fidelity ambient acoustic audio in WAV format.
    No external network calls, zero 403 Forbidden errors, plays in any browser.
    """
    num_samples = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, num_samples, endpoint=False)

    if sound_type == "432 Hz Healing Harmony":
        # 432 Hz fundamental with gentle 216 Hz sub-octave and 864 Hz harmonic
        signal = 0.35 * np.sin(2 * np.pi * 432 * t)
        signal += 0.20 * np.sin(2 * np.pi * 216 * t)
        signal += 0.08 * np.sin(2 * np.pi * 864 * t)
        # Gentle tremolo / vibrato
        vibrato = 0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t)
        signal = signal * vibrato

    elif sound_type == "528 Hz Solfeggio Clarity":
        # 528 Hz transformation frequency with 5 Hz theta binaural beat
        carrier = np.sin(2 * np.pi * 528 * t)
        beat = np.sin(2 * np.pi * (528 + 5.5) * t)
        signal = 0.3 * (carrier + beat)
        # Slow breathing envelope
        envelope = 0.8 + 0.2 * np.sin(2 * np.pi * 0.125 * t)
        signal = signal * envelope

    elif sound_type == "Ocean Surf Waves":
        # White noise passed through low-frequency surge envelope
        raw_noise = np.random.normal(0, 1, num_samples)
        # Cumulative sum creates Brownian/pink characteristic
        pink_noise = np.cumsum(raw_noise)
        pink_noise = pink_noise - np.mean(pink_noise)
        pink_noise = pink_noise / (np.max(np.abs(pink_noise)) + 1e-6)
        # Ocean swell envelope: 0.1 Hz wave cycle (10 seconds per wave)
        swell = (0.5 * (1 + np.sin(2 * np.pi * 0.1 * t))) ** 2
        signal = pink_noise * (0.15 + 0.45 * swell)

    elif sound_type == "Deep Brown Noise":
        # 1/f^2 Brownian noise for sensory down-regulation
        raw_noise = np.random.normal(0, 1, num_samples)
        brown = np.cumsum(raw_noise)
        brown = brown - np.mean(brown)
        signal = 0.4 * brown / (np.max(np.abs(brown)) + 1e-6)

    elif sound_type == "Gentle Rain Ambience":
        # Filtered high-density droplets simulation
        droplets = np.random.normal(0, 0.4, num_samples)
        smooth_rain = np.convolve(droplets, np.ones(5) / 5, mode="same")
        # Periodic gust envelope
        gust = 0.7 + 0.3 * np.sin(2 * np.pi * 0.08 * t)
        signal = 0.35 * smooth_rain * gust

    else:
        # Default gentle harmonic chime
        signal = 0.3 * np.sin(2 * np.pi * 432 * t)

    # Normalize and convert to 16-bit PCM WAV
    max_val = np.max(np.abs(signal))
    if max_val > 0:
        signal = signal / max_val * 0.85
    int16_samples = (signal * 32767).astype(np.int16)

    # Write WAV to in-memory buffer
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)  # Mono
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(int16_samples.tobytes())

    return buf.getvalue()
