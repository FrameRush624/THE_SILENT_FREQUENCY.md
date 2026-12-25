import json
from pathlib import Path

import pytest

from silent_frequency.asset_tools import build_prompt_sheet, export_prompt_sheet


def test_prompt_sheet_contains_global_rules_and_scene_cues(tmp_path: Path):
    source = tmp_path / "plan.json"
    source.write_text(json.dumps({
        "project": "The Silent Frequency",
        "episode_id": "s01e01",
        "global_visual_rules": {"style": "cinematic", "negative_prompt": "watermark"},
        "scenes": [{
            "scene_id": 1, "name": "The Signal",
            "visual_prompt": "A radio in a dark room.",
            "camera": "slow push-in",
            "audio_cues": ["radio static", "hard cut to silence"],
        }],
    }), encoding="utf-8")

    result = build_prompt_sheet(source)

    assert "# The Silent Frequency — s01e01" in result
    assert "A radio in a dark room." in result
    assert "radio static" in result
    assert "watermark" in result


def test_prompt_sheet_rejects_missing_visual_prompt(tmp_path: Path):
    source = tmp_path / "plan.json"
    source.write_text(json.dumps({"scenes": [{"scene_id": 1}]}), encoding="utf-8")

    with pytest.raises(ValueError, match="visual_prompt"):
        build_prompt_sheet(source)


def test_export_creates_parent_directory(tmp_path: Path):
    source = tmp_path / "plan.json"
    source.write_text(json.dumps({
        "scenes": [{"visual_prompt": "A hallway."}]
    }), encoding="utf-8")
    output = export_prompt_sheet(source, tmp_path / "production" / "prompts.md")

    assert output.is_file()
    assert "A hallway." in output.read_text(encoding="utf-8")
