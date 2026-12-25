"""Cross-check episode scripts, visual prompts, and supplied media files."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def audit_episode(
    episode_manifest: str | Path,
    asset_plan: str | Path,
) -> dict[str, Any]:
    episode_path = Path(episode_manifest).resolve()
    plan_path = Path(asset_plan).resolve()
    episode: dict[str, Any] = json.loads(episode_path.read_text(encoding="utf-8"))
    plan: dict[str, Any] = json.loads(plan_path.read_text(encoding="utf-8"))
    scenes = episode.get("scenes")
    planned = plan.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("episode manifest must contain a non-empty scenes array")
    if not isinstance(planned, list) or not planned:
        raise ValueError("asset plan must contain a non-empty scenes array")

    issues: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    plan_by_id: dict[int, dict[str, Any]] = {}
    for index, item in enumerate(planned, start=1):
        if not isinstance(item, dict):
            issues.append({"code": "invalid_asset_scene", "message": f"Asset scene {index} is not an object."})
            continue
        try:
            scene_id = int(item.get("scene_id", index))
        except (TypeError, ValueError):
            issues.append({"code": "invalid_scene_id", "message": f"Asset scene {index} has an invalid scene_id."})
            continue
        if scene_id in plan_by_id:
            issues.append({"code": "duplicate_asset_scene", "message": f"Asset plan repeats scene_id {scene_id}."})
        plan_by_id[scene_id] = item

    seen: set[int] = set()
    total_seconds = 0.0
    media_ready = 0
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            issues.append({"code": "invalid_episode_scene", "message": f"Episode scene {index} is not an object."})
            continue
        try:
            scene_id = int(scene.get("id", index))
            duration = float(scene.get("duration_seconds", 0))
        except (TypeError, ValueError):
            issues.append({"code": "invalid_scene_metadata", "message": f"Episode scene {index} has invalid id or duration."})
            continue
        if scene_id in seen:
            issues.append({"code": "duplicate_episode_scene", "message": f"Episode manifest repeats scene id {scene_id}."})
        seen.add(scene_id)
        if duration <= 0:
            issues.append({"code": "invalid_duration", "message": f"Scene {scene_id} must have a positive duration."})
        else:
            total_seconds += duration

        asset = plan_by_id.get(scene_id)
        if asset is None:
            issues.append({"code": "missing_asset_plan_scene", "message": f"Scene {scene_id} has no matching visual asset plan."})
        else:
            if str(asset.get("name", "")).strip() != str(scene.get("name", "")).strip():
                warnings.append({"code": "scene_name_mismatch", "message": f"Scene {scene_id} names differ between script and asset plan."})
            if not str(asset.get("visual_prompt", "")).strip():
                issues.append({"code": "missing_visual_prompt", "message": f"Scene {scene_id} has no visual prompt."})
            if not str(asset.get("camera", "")).strip():
                warnings.append({"code": "missing_camera_direction", "message": f"Scene {scene_id} has no camera direction."})
            if not isinstance(asset.get("audio_cues", []), list) or not asset.get("audio_cues", []):
                warnings.append({"code": "missing_audio_cues", "message": f"Scene {scene_id} has no audio cues."})

        image = scene.get("image")
        audio = scene.get("audio")
        for kind, value in (("image", image), ("audio", audio)):
            if kind == "image" and not value:
                issues.append({"code": "missing_image_path", "message": f"Scene {scene_id} has no image path in episode manifest."})
                continue
            if value:
                media_path = (episode_path.parent / str(value)).resolve()
                if not media_path.is_file():
                    issues.append({"code": f"missing_{kind}_file", "message": f"Scene {scene_id} {kind} file not found: {media_path}."})
        if image and (episode_path.parent / str(image)).is_file():
            media_ready += 1

    extra_ids = sorted(set(plan_by_id) - seen)
    for scene_id in extra_ids:
        warnings.append({"code": "unused_asset_plan_scene", "message": f"Asset plan contains scene {scene_id}, absent from episode manifest."})

    return {
        "episode_id": episode.get("id", "unknown"),
        "scene_count": len(scenes),
        "total_duration_seconds": round(total_seconds, 2),
        "media_ready_scenes": media_ready,
        "issues": issues,
        "warnings": warnings,
        "ready_to_render": not issues and len(scenes) == len(seen),
    }


def format_audit_report(report: dict[str, Any]) -> str:
    lines = [
        f"# Production readiness — {report['episode_id']}",
        "",
        f"- Scenes: {report['scene_count']}",
        f"- Planned runtime: {report['total_duration_seconds'] / 60:.1f} minutes",
        f"- Scenes with image files: {report['media_ready_scenes']}/{report['scene_count']}",
        f"- Render readiness: {'READY' if report['ready_to_render'] else 'NOT READY'}",
        "",
        "## Blocking issues",
        "",
    ]
    lines.extend([f"- **{item['code']}** — {item['message']}" for item in report["issues"]] or ["- None"])
    lines.extend(["", "## Warnings", ""])
    lines.extend([f"- **{item['code']}** — {item['message']}" for item in report["warnings"]] or ["- None"])
    return "\n".join(lines) + "\n"
