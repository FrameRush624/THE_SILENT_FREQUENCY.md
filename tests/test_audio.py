import wave
from pathlib import Path

import pytest

from silent_frequency.audio import generate_effect, generate_sound_pack


def test_generate_effect_writes_valid_wav(tmp_path: Path):
    output = generate_effect("hum", tmp_path / "hum.wav", duration=0.25, sample_rate=8000)
    with wave.open(str(output), "rb") as wav:
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2
        assert wav.getframerate() == 8000
        assert wav.getnframes() == 2000


def test_generate_sound_pack_creates_six_effects(tmp_path: Path):
    outputs = generate_sound_pack(tmp_path / "sfx")
    assert len(outputs) == 6
    assert all(path.is_file() for path in outputs)


def test_unknown_effect_is_rejected(tmp_path: Path):
    with pytest.raises(ValueError, match="unsupported sound effect"):
        generate_effect("unknown", tmp_path / "bad.wav", duration=0.1, sample_rate=8000)
