"""Generate original, offline sound-effect WAVs with Python's standard library.

No API, account, subscription, or downloaded sound library is required.
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path


def _sample(effect: str, t: float, duration: float, rng: random.Random) -> float:
    fade = min(1.0, t / 0.12, (duration - t) / 0.25)
    fade = max(0.0, fade)
    if effect == "static":
        value = rng.uniform(-1.0, 1.0) * 0.28
    elif effect == "hum":
        value = 0.22 * math.sin(2 * math.pi * 60 * t) + 0.07 * math.sin(2 * math.pi * 120 * t)
    elif effect == "drone":
        swell = 0.65 + 0.35 * math.sin(2 * math.pi * 0.16 * t)
        value = swell * (0.22 * math.sin(2 * math.pi * 48 * t) + 0.11 * math.sin(2 * math.pi * 73 * t))
    elif effect == "beep":
        active = (t % 1.2) < 0.16
        value = 0.24 * math.sin(2 * math.pi * 880 * t) if active else 0.0
    elif effect == "glitch":
        burst = rng.random() < 0.035
        value = rng.uniform(-0.85, 0.85) if burst else 0.035 * math.sin(2 * math.pi * 90 * t)
    elif effect == "roomtone":
        value = 0.025 * math.sin(2 * math.pi * 50 * t) + rng.uniform(-0.012, 0.012)
    else:
        raise ValueError(f"unsupported sound effect: {effect}")
    return max(-1.0, min(1.0, value * fade))


def generate_effect(
    effect: str,
    output_path: str | Path,
    duration: float = 6.0,
    sample_rate: int = 44100,
    seed: int = 17,
) -> Path:
    """Write one normalized 16-bit mono WAV sound effect."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    if sample_rate < 8000:
        raise ValueError("sample_rate must be at least 8000 Hz")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    frame_count = round(duration * sample_rate)
    with wave.open(str(output), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        chunk_size = 8192
        for start in range(0, frame_count, chunk_size):
            end = min(frame_count, start + chunk_size)
            frames = bytearray()
            for index in range(start, end):
                t = index / sample_rate
                value = _sample(effect, t, duration, rng)
                frames.extend(struct.pack("<h", round(value * 32767)))
            wav.writeframesraw(frames)
    return output


def generate_sound_pack(output_dir: str | Path) -> list[Path]:
    """Create a small reusable pack of original ambience and glitch effects."""
    root = Path(output_dir)
    presets = {
        "radio_static.wav": ("static", 8.0),
        "fluorescent_hum.wav": ("hum", 8.0),
        "low_frequency_drone.wav": ("drone", 10.0),
        "cctv_alert_beep.wav": ("beep", 4.0),
        "analog_glitch.wav": ("glitch", 5.0),
        "apartment_roomtone.wav": ("roomtone", 10.0),
    }
    return [
        generate_effect(effect, root / filename, duration, seed=17 + index)
        for index, (filename, (effect, duration)) in enumerate(presets.items())
    ]
