"""Generate SRT captions from timed scene manifests."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{millis:03}"


def generate_srt(manifest_path: str | Path) -> str:
    manifest = Path(manifest_path)
    data: dict[str, Any] = json.loads(manifest.read_text(encoding="utf-8"))
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("manifest must contain a non-empty scenes array")

    entries: list[str] = []
    elapsed = 0.0
    caption_number = 1
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index} must be an object")
        duration = float(scene.get("duration_seconds", 5))
        if duration <= 0:
            raise ValueError(f"scene {index} duration_seconds must be positive")
        caption = str(scene.get("caption", "")).strip()
        if caption:
            start = elapsed
            end = elapsed + duration
            entries.append(
                f"{caption_number}\n{_timestamp(start)} --> {_timestamp(end)}\n{caption}\n"
            )
            caption_number += 1
        elapsed += duration
    return "\n".join(entries) + ("\n" if entries else "")
