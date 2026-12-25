import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_shorts_mix_plan_has_twelve_scene_mix_definitions():
    plan_path = ROOT / "content/audio/shorts_mix_plan.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    assert len(plan["mixes"]) == 12
    assert all(len(mix["tracks"]) >= 2 for mix in plan["mixes"])
    assert all(mix["output"].endswith(".wav") for mix in plan["mixes"])


def test_every_short_render_scene_references_its_audio_mix():
    paths = [
        ROOT / "content/shorts/render_manifests/short_01_camera_09.json",
        ROOT / "content/shorts/render_manifests/short_02_the_voice.json",
        ROOT / "content/shorts/render_manifests/short_03_subject_017.json",
    ]
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert all(scene.get("audio", "").endswith(".wav") for scene in data["scenes"])
