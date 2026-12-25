"""Offline WAV mixer for combining generated ambience and dialogue tracks."""
from __future__ import annotations

import json
import struct
import wave
from pathlib import Path
from typing import Any


def mix_wav_files(
    tracks: list[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    if not tracks:
        raise ValueError("at least one audio track is required")
    loaded: list[tuple[list[int], int, float]] = []
    sample_rate: int | None = None
    for index, track in enumerate(tracks, start=1):
        path = Path(track["path"])
        gain = float(track.get("gain", 1.0))
        if gain < 0:
            raise ValueError(f"track {index} gain cannot be negative")
        with wave.open(str(path), "rb") as wav:
            if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getcomptype() != "NONE":
                raise ValueError(f"track {index} must be uncompressed 16-bit mono PCM WAV")
            rate = wav.getframerate()
            if sample_rate is not None and rate != sample_rate:
                raise ValueError("all audio tracks must use the same sample rate")
            sample_rate = rate
            raw = wav.readframes(wav.getnframes())
        count = len(raw) // 2
        samples = list(struct.unpack("<" + "h" * count, raw)) if count else []
        loaded.append((samples, rate, gain))

    frame_count = max(len(samples) for samples, _, _ in loaded)
    mixed = [0.0] * frame_count
    for samples, _, gain in loaded:
        for index, value in enumerate(samples):
            mixed[index] += value * gain
    peak = max((abs(value) for value in mixed), default=0.0)
    scale = min(1.0, 27852.0 / peak) if peak else 1.0

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate or 44100)
        frames = bytearray()
        for value in mixed:
            frames.extend(struct.pack("<h", max(-32768, min(32767, round(value * scale)))))
        wav.writeframes(bytes(frames))
    return output


def execute_mix_plan(plan_path: str | Path) -> list[Path]:
    plan_file = Path(plan_path).resolve()
    data: dict[str, Any] = json.loads(plan_file.read_text(encoding="utf-8"))
    mixes = data.get("mixes")
    if not isinstance(mixes, list) or not mixes:
        raise ValueError("mix plan must contain a non-empty mixes array")
    outputs: list[Path] = []
    for index, mix in enumerate(mixes, start=1):
        if not isinstance(mix, dict) or not isinstance(mix.get("tracks"), list):
            raise ValueError(f"mix {index} must contain a tracks array")
        tracks = []
        for track in mix["tracks"]:
            tracks.append({
                "path": (plan_file.parent / str(track["path"])).resolve(),
                "gain": track.get("gain", 1.0),
            })
        output = (plan_file.parent / str(mix["output"])).resolve()
        outputs.append(mix_wav_files(tracks, output))
    return outputs
