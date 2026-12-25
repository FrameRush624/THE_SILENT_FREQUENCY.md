import json
from pathlib import Path

from silent_frequency.subtitles import generate_srt


ROOT = Path(__file__).resolve().parents[1]
SHORT_MANIFESTS = [
    ROOT / "content/shorts/render_manifests/short_01_camera_09.json",
    ROOT / "content/shorts/render_manifests/short_02_the_voice.json",
    ROOT / "content/shorts/render_manifests/short_03_subject_017.json",
]
EXPECTED_SECONDS = [35, 35, 40]


def test_short_render_manifests_have_vertical_timing_and_captions():
    for manifest_path, expected in zip(SHORT_MANIFESTS, EXPECTED_SECONDS):
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["format"] == "vertical"
        assert sum(scene["duration_seconds"] for scene in data["scenes"]) == expected
        assert all(scene.get("image") for scene in data["scenes"])
        srt = generate_srt(manifest_path)
        assert "-->" in srt
        assert srt.strip()
