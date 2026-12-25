import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_shorts_mix_outputs_match_every_render_manifest_audio_path():
    plan_path = ROOT / "content/audio/shorts_mix_plan.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    planned_outputs = {
        (plan_path.parent / mix["output"]).resolve()
        for mix in plan["mixes"]
    }

    manifest_paths = sorted((ROOT / "content/shorts/render_manifests").glob("*.json"))
    assert len(manifest_paths) == 3
    referenced_audio = set()
    for manifest_path in manifest_paths:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for scene in manifest["scenes"]:
            referenced_audio.add((manifest_path.parent / scene["audio"]).resolve())

    assert len(referenced_audio) == 12
    assert planned_outputs == referenced_audio
