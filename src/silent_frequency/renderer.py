"""Offline FFmpeg renderer for image-based scene manifests.

Manifest paths are resolved relative to the manifest file. Rendering is opt-in:
the CLI requires --execute and the project must not be in dry-run mode.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RenderScene:
    name: str
    image: Path
    duration: float
    audio: Path | None = None


@dataclass(frozen=True)
class RenderPlan:
    width: int
    height: int
    fps: int
    scenes: tuple[RenderScene, ...]
    missing: tuple[Path, ...]


def load_render_plan(manifest_path: str | Path, video_format: str = "landscape") -> RenderPlan:
    manifest = Path(manifest_path).resolve()
    data: dict[str, Any] = json.loads(manifest.read_text(encoding="utf-8"))
    if video_format not in {"landscape", "vertical"}:
        raise ValueError("format must be 'landscape' or 'vertical'")
    width, height = (1920, 1080) if video_format == "landscape" else (1080, 1920)
    raw_scenes = data.get("scenes")
    if not isinstance(raw_scenes, list) or not raw_scenes:
        raise ValueError("manifest must contain a non-empty scenes array")

    scenes: list[RenderScene] = []
    missing: list[Path] = []
    for index, item in enumerate(raw_scenes, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"scene {index} must be an object")
        image_value = item.get("image")
        if not image_value:
            missing.append(manifest.parent / f"<scene-{index}-image-not-set>")
            continue
        image_path = (manifest.parent / str(image_value)).resolve()
        duration = float(item.get("duration_seconds", 5))
        if duration <= 0:
            raise ValueError(f"scene {index} duration_seconds must be positive")
        audio_value = item.get("audio")
        audio_path = (manifest.parent / str(audio_value)).resolve() if audio_value else None
        if not image_path.is_file():
            missing.append(image_path)
        if audio_path and not audio_path.is_file():
            missing.append(audio_path)
        scenes.append(RenderScene(str(item.get("name", f"Scene {index}")), image_path, duration, audio_path))
    return RenderPlan(width, height, 30, tuple(scenes), tuple(missing))


def render_video(plan: RenderPlan, output_path: str | Path) -> Path:
    """Render scene stills with a restrained Ken Burns move, then concatenate."""
    if plan.missing:
        raise ValueError("missing media assets: " + ", ".join(str(p) for p in plan.missing))
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add it to PATH.")
    output = Path(output_path).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="silent-frequency-") as temp_dir:
        temp = Path(temp_dir)
        segment_paths: list[Path] = []
        for index, scene in enumerate(plan.scenes, start=1):
            segment = temp / f"scene_{index:03d}.mp4"
            frames = max(1, round(scene.duration * plan.fps))
            zoom_filter = (
                f"scale={plan.width * 2}:{plan.height * 2}:force_original_aspect_ratio=increase,"
                f"crop={plan.width * 2}:{plan.height * 2},"
                f"zoompan=z='min(zoom+0.0005,1.08)':d={frames}:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"s={plan.width}x{plan.height}:fps={plan.fps},format=yuv420p"
            )
            command = [ffmpeg, "-y", "-loop", "1", "-i", str(scene.image)]
            if scene.audio:
                command += ["-i", str(scene.audio)]
            else:
                command += ["-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=44100"]
            command += [
                "-vf", zoom_filter, "-t", str(scene.duration),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                "-c:a", "aac", "-ar", "44100", "-ac", "1",
                "-af", "apad", "-movflags", "+faststart", str(segment),
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)
            segment_paths.append(segment)

        concat_file = temp / "concat.txt"
        concat_file.write_text(
            "".join(f"file '{path.as_posix()}'\n" for path in segment_paths),
            encoding="utf-8",
        )
        subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
             "-c", "copy", "-movflags", "+faststart", str(output)],
            check=True, capture_output=True, text=True,
        )
    return output
