import json
from pathlib import Path

import pytest

from silent_frequency.renderer import load_render_plan


def test_loads_landscape_and_vertical_dimensions(tmp_path: Path):
    image = tmp_path / "frame.jpg"
    image.write_bytes(b"placeholder")
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({
        "scenes": [{"name": "Opening", "image": "frame.jpg", "duration_seconds": 4}]
    }), encoding="utf-8")

    landscape = load_render_plan(manifest)
    vertical = load_render_plan(manifest, "vertical")

    assert (landscape.width, landscape.height) == (1920, 1080)
    assert (vertical.width, vertical.height) == (1080, 1920)
    assert landscape.scenes[0].duration == 4
    assert not landscape.missing


def test_missing_scene_image_is_reported(tmp_path: Path):
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({"scenes": [{"name": "Opening"}]}), encoding="utf-8")

    plan = load_render_plan(manifest)

    assert len(plan.missing) == 1
    assert "scene-1-image-not-set" in str(plan.missing[0])


def test_rejects_unknown_format(tmp_path: Path):
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({"scenes": [{"image": "frame.jpg"}]}), encoding="utf-8")

    with pytest.raises(ValueError, match="format"):
        load_render_plan(manifest, "square")
