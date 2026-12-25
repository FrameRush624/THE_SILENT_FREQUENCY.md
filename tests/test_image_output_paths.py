import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_episode_image_manifest_paths_match_comfyui_default_output():
    manifest = json.loads((ROOT / "content/episodes/season_01_episode_01.json").read_text(encoding="utf-8"))
    for index, scene in enumerate(manifest["scenes"], start=1):
        assert scene["image"] == f"../../assets/generated/episode_01/scene_{index:02d}.png"


def test_short_image_manifest_paths_match_comfyui_output_folders():
    paths = [
        ROOT / "content/shorts/render_manifests/short_01_camera_09.json",
        ROOT / "content/shorts/render_manifests/short_02_the_voice.json",
        ROOT / "content/shorts/render_manifests/short_03_subject_017.json",
    ]
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        for index, scene in enumerate(data["scenes"], start=1):
            expected = f"../../../assets/generated/{data['id']}/scene_{index:02d}.png"
            assert scene["image"] == expected
