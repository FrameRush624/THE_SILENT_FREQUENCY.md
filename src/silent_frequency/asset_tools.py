"""Production prompt-sheet exporter for visual and sound asset planning."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_prompt_sheet(plan_path: str | Path) -> str:
    """Convert an episode asset-plan JSON into a copy-ready Markdown brief."""
    source = Path(plan_path)
    data: dict[str, Any] = json.loads(source.read_text(encoding="utf-8"))
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("asset plan must contain a non-empty scenes array")

    rules = data.get("global_visual_rules", {})
    lines = [
        f"# {data.get('project', 'Production')} — {data.get('episode_id', 'Episode')}",
        "",
        "## Global visual direction",
        "",
        f"**Style:** {rules.get('style', 'Not specified')}",
        "",
        f"**Continuity:** {rules.get('continuity', 'Not specified')}",
        "",
        f"**Negative prompt:** {rules.get('negative_prompt', 'Not specified')}",
        "",
        f"**Text policy:** {rules.get('text_policy', 'Add titles and interface text in post-production.')}",
        "",
        "---",
        "",
    ]

    seen: set[int] = set()
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index} must be an object")
        scene_id = int(scene.get("scene_id", index))
        if scene_id in seen:
            raise ValueError(f"duplicate scene_id: {scene_id}")
        seen.add(scene_id)
        prompt = str(scene.get("visual_prompt", "")).strip()
        if not prompt:
            raise ValueError(f"scene {scene_id} is missing visual_prompt")
        cues = scene.get("audio_cues", [])
        if not isinstance(cues, list):
            raise ValueError(f"scene {scene_id} audio_cues must be an array")
        lines.extend([
            f"## Scene {scene_id:02d} — {scene.get('name', f'Scene {scene_id}')}",
            "",
            "**Image prompt**",
            "",
            prompt,
            "",
            f"**Camera:** {scene.get('camera', 'Not specified')}",
            "",
            "**Audio / sound design cues**",
            "",
        ])
        lines.extend([f"- {cue}" for cue in cues] or ["- No audio cues specified."])
        lines.extend(["", "---", ""])

    return "\n".join(lines).rstrip() + "\n"


def export_prompt_sheet(plan_path: str | Path, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_prompt_sheet(plan_path), encoding="utf-8")
    return output
