import json
import struct
import wave
from pathlib import Path

from silent_frequency.audio_mix import execute_mix_plan, mix_wav_files


def write_test_wav(path: Path, values: list[int], rate: int = 8000):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(struct.pack("<" + "h" * len(values), *values))


def test_mix_wav_files_combines_tracks_and_writes_pcm(tmp_path: Path):
    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    write_test_wav(first, [1000, 1000, 1000])
    write_test_wav(second, [2000, 2000])
    output = mix_wav_files([{"path": first}, {"path": second, "gain": 0.5}], tmp_path / "mix.wav")

    with wave.open(str(output), "rb") as wav:
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2
        assert wav.getframerate() == 8000
        assert wav.getnframes() == 3


def test_mix_plan_resolves_relative_paths(tmp_path: Path):
    plan_dir = tmp_path / "plan"
    write_test_wav(plan_dir / "a.wav", [100, 200])
    (plan_dir / "mix.json").write_text(json.dumps({
        "mixes": [{
            "output": "out/scene.wav",
            "tracks": [{"path": "a.wav", "gain": 0.8}]
        }]
    }), encoding="utf-8")
    outputs = execute_mix_plan(plan_dir / "mix.json")
    assert outputs == [(plan_dir / "out/scene.wav").resolve()]
    assert outputs[0].is_file()


def test_mix_resamples_lower_rate_dialogue_to_highest_track_rate(tmp_path: Path):
    first = tmp_path / "ambience.wav"
    second = tmp_path / "dialogue.wav"
    write_test_wav(first, [1000] * 8, 16000)
    write_test_wav(second, [500] * 4, 8000)
    output = mix_wav_files([{"path": first}, {"path": second}], tmp_path / "out.wav")

    with wave.open(str(output), "rb") as wav:
        assert wav.getframerate() == 16000
        # Both tracks represent 0.5 seconds; output stays at the higher rate.
        assert wav.getnframes() == 8
