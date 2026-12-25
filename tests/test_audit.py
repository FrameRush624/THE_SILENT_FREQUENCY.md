import json
from pathlib import Path

from silent_frequency.audit import audit_episode, format_audit_report


def write_json(path: Path, value: dict):
    path.write_text(json.dumps(value), encoding="utf-8")


def test_audit_matches_script_and_asset_plan_and_reports_missing_media(tmp_path: Path):
    episode = tmp_path / "episode.json"
    plan = tmp_path / "assets.json"
    write_json(episode, {"id": "s01e01", "scenes": [
        {"id": 1, "name": "Opening", "duration_seconds": 40},
        {"id": 2, "name": "Hallway", "duration_seconds": 40},
    ]})
    write_json(plan, {"scenes": [
        {"scene_id": 1, "name": "Opening", "visual_prompt": "A radio.", "camera": "push in", "audio_cues": ["static"]},
        {"scene_id": 2, "name": "Hallway", "visual_prompt": "An empty hall.", "camera": "locked", "audio_cues": ["hum"]},
    ]})

    report = audit_episode(episode, plan)

    assert report["scene_count"] == 2
    assert report["total_duration_seconds"] == 80
    assert not report["ready_to_render"]
    assert sum(item["code"] == "missing_image_path" for item in report["issues"]) == 2
    assert "NOT READY" in format_audit_report(report)


def test_audit_ready_when_all_image_files_exist(tmp_path: Path):
    episode_dir = tmp_path / "episode"
    episode_dir.mkdir()
    image = episode_dir / "scene.jpg"
    image.write_bytes(b"image placeholder")
    episode = episode_dir / "episode.json"
    plan = episode_dir / "assets.json"
    write_json(episode, {"id": "s01e01", "scenes": [
        {"id": 1, "name": "Opening", "duration_seconds": 5, "image": "scene.jpg"}
    ]})
    write_json(plan, {"scenes": [
        {"scene_id": 1, "name": "Opening", "visual_prompt": "A radio.", "camera": "push", "audio_cues": ["static"]}
    ]})

    report = audit_episode(episode, plan)

    assert report["ready_to_render"]
    assert report["media_ready_scenes"] == 1


def test_audit_reports_missing_prompt(tmp_path: Path):
    episode = tmp_path / "episode.json"
    plan = tmp_path / "assets.json"
    write_json(episode, {"scenes": [{"id": 1, "name": "Opening", "duration_seconds": 5}]})
    write_json(plan, {"scenes": [{"scene_id": 1, "name": "Opening", "visual_prompt": ""}]})

    report = audit_episode(episode, plan)

    assert any(item["code"] == "missing_visual_prompt" for item in report["issues"])
