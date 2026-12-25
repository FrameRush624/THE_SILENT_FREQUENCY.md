"""Offline WAV mixer for combining generated ambience and dialogue tracks."""
from __future__ import annotations

import json
import struct
import wave
from pathlib import Path
from typing import Any


def _resample(samples: list[int], source_rate: int, target_rate: int) -> list[int]:
    """Linearly resample mono PCM samples while preserving their duration."""
    if source_rate == target_rate or not samples:
        return samples
    target_count = max(1, round(len(samples) * target_rate / source_rate))
    if len(samples) == 1:
        return samples * target_count
    converted: list[int] = []
    scale = source_rate / target_rate
    for index in range(target_count):
        position = min(index * scale, len(samples) - 1)
        left = int(position)
        right = min(left + 1, len(samples) - 1)
        fraction = position - left
        converted.append(round(samples[left] * (1.0 - fraction) + samples[right] * fraction))
    return converted


def mix_wav_files(
    tracks: list[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    if not tracks:
        raise ValueError("at least one audio track is required")
    loaded: list[tuple[list[int], int, float]] = []
    sample_rates: list[int] = []
    for index, track in enumerate(tracks, start=1):
        path = Path(track["path"])
        gain = float(track.get("gain", 1.0))
        if gain < 0:
            raise ValueError(f"track {index} gain cannot be negative")
        with wave.open(str(path), "rb") as wav:
            if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getcomptype() != "NONE":
                raise ValueError(f"track {index} must be uncompressed 16-bit mono PCM WAV")
            rate = wav.getframerate()
            sample_rates.append(rate)
            raw = wav.readframes(wav.getnframes())
        count = len(raw) // 2
        samples = list(struct.unpack("<" + "h" * count, raw)) if count else []
        loaded.append((samples, rate, gain))

    # Prefer the highest input rate so lower-rate dialogue (e.g. eSpeak NG)
    # can be mixed with 44.1 kHz generated ambience without failing the pipeline.
    sample_rate = max(sample_rates)
    normalized = [
        (_resample(samples, rate, sample_rate), gain)
        for samples, rate, gain in loaded
    ]
    frame_count = max(len(samples) for samples, _ in normalized)
    mixed = [0.0] * frame_count
    for samples, gain in normalized:
        for index, value in enumerate(samples):
            mixed[index] += value * gain
    peak = max((abs(value) for value in mixed), default=0.0)
    scale = min(1.0, 27852.0 / peak) if peak else 1.0

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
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
