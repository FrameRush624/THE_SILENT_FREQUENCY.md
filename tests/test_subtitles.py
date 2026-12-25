import json
from pathlib import Path

import pytest

from silent_frequency.subtitles import generate_srt


def test_generates_sequential_srt_timestamps(tmp_path: Path):
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({"scenes": [
        {"duration_seconds": 4, "caption": "First line"},
        {"duration_seconds": 3, "caption": "Second line"},
    ]}), encoding="utf-8")

    result = generate_srt(manifest)

    assert "1\n00:00:00,000 --> 00:00:04,000\nFirst line" in result
    assert "2\n00:00:04,000 --> 00:00:07,000\nSecond line" in result


def test_skips_scenes_without_caption_but_keeps_timing(tmp_path: Path):
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({"scenes": [
        {"duration_seconds": 5},
        {"duration_seconds": 2, "caption": "Voice returns"},
    ]}), encoding="utf-8")

    assert "00:00:05,000 --> 00:00:07,000" in generate_srt(manifest)


def test_rejects_nonpositive_duration(tmp_path: Path):
    manifest = tmp_path / "episode.json"
    manifest.write_text(json.dumps({"scenes": [{"duration_seconds": 0, "caption": "Bad"}]}), encoding="utf-8")

    with pytest.raises(ValueError, match="positive"):
        generate_srt(manifest)
