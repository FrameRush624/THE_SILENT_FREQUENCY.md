import json
from pathlib import Path

from silent_frequency.asset_tools import build_prompt_sheet


ROOT = Path(__file__).resolve().parents[1]
SHORT_PLANS = [
    ROOT / "content/shorts/short_01_camera_09_asset_plan.json",
    ROOT / "content/shorts/short_02_the_voice_asset_plan.json",
    ROOT / "content/shorts/short_03_subject_017_asset_plan.json",
]


def test_all_short_asset_plans_are_valid_and_exportable():
    for plan_path in SHORT_PLANS:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
        assert data["episode_id"].startswith("short_")
        assert "vertical 9:16" in data["global_visual_rules"]["style"]
        assert len(data["scenes"]) >= 4
        prompt_sheet = build_prompt_sheet(plan_path)
        assert "Image prompt" in prompt_sheet
        assert "Camera:" in prompt_sheet
        assert "Audio / sound design cues" in prompt_sheet


def test_short_asset_plan_scene_ids_are_unique():
    for plan_path in SHORT_PLANS:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
        ids = [scene["scene_id"] for scene in data["scenes"]]
        assert len(ids) == len(set(ids))
