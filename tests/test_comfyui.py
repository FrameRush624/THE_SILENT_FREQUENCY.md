import json
from pathlib import Path

import pytest

from silent_frequency import comfyui


def test_build_workflow_contains_required_comfyui_nodes():
    workflow = comfyui.build_workflow(
        "cinematic radio", "watermark", "local-model.safetensors",
        720, 1280, 42,
    )
    assert workflow["1"]["class_type"] == "CheckpointLoaderSimple"
    assert workflow["2"]["inputs"]["text"] == "cinematic radio"
    assert workflow["3"]["inputs"]["text"] == "watermark"
    assert workflow["4"]["inputs"]["width"] == 720
    assert workflow["4"]["inputs"]["height"] == 1280
    assert workflow["7"]["class_type"] == "SaveImage"


def test_workflow_rejects_dimensions_not_divisible_by_eight():
    with pytest.raises(ValueError, match="divisible by 8"):
        comfyui.build_workflow("prompt", "negative", "model", 721, 1280, 1)


def test_generate_from_asset_plan_uses_vertical_scene_prompts(tmp_path: Path, monkeypatch):
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({
        "global_visual_rules": {
            "style": "vertical 9:16 cinematic",
            "continuity": "same character",
            "negative_prompt": "text, watermark"
        },
        "scenes": [
            {"scene_id": 1, "visual_prompt": "A dark corridor."},
            {"scene_id": 2, "visual_prompt": "A radio on a desk."}
        ]
    }), encoding="utf-8")
    calls = []

    def fake_generate(prompt, negative, checkpoint, output, base_url, width, height, **kwargs):
        calls.append((prompt, negative, checkpoint, width, height))
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        Path(output).write_bytes(b"fake image")
        return Path(output)

    monkeypatch.setattr(comfyui, "generate_scene_image", fake_generate)
    outputs = comfyui.generate_from_asset_plan(
        plan, tmp_path / "out", "local-model.safetensors", video_format="vertical"
    )

    assert [path.name for path in outputs] == ["scene_01.png", "scene_02.png"]
    assert all(call[3:] == (720, 1280) for call in calls)
    assert "same character" in calls[0][0]
    assert calls[0][1] == "text, watermark"

def test_comfyui_remote_server_is_blocked():
    with pytest.raises(ValueError, match="must run locally"):
        comfyui.generate_scene_image(
            "prompt", "negative", "model.safetensors", "out.png",
            base_url="https://hosted.example.com",
        )


def test_comfyui_accepts_loopback_server_url(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(comfyui, "_request_json", lambda *args, **kwargs: {"prompt_id": "job"})
    def fail_history(*args, **kwargs):
        raise AssertionError("test should stop before polling")
    monkeypatch.setattr(comfyui, "_request_json", lambda *args, **kwargs: {"prompt_id": "job"})
    with pytest.raises(TimeoutError):
        comfyui.generate_scene_image(
            "prompt", "negative", "model.safetensors", tmp_path / "out.png",
            base_url="http://127.0.0.1:8188", timeout=0,
        )
