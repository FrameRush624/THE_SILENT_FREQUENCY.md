import json
from pathlib import Path

import pytest

from silent_frequency import voice


def test_synthesize_voice_script_uses_local_piper_and_writes_files(tmp_path: Path, monkeypatch):
    model = tmp_path / "voice.onnx"
    model.write_bytes(b"model")
    script = tmp_path / "lines.json"
    script.write_text(json.dumps({
        "lines": [
            {"id": "daniel_01", "speaker": "Daniel", "model": "voice.onnx", "text": "Ethan, can you hear me?"},
            {"id": "ethan_01", "speaker": "Ethan", "model": "voice.onnx", "text": "Daniel?"},
        ]
    }), encoding="utf-8")
    monkeypatch.setattr(voice.shutil, "which", lambda _: "piper")

    def fake_run(args, **kwargs):
        output = Path(args[args.index("--output_file") + 1])
        output.write_bytes(b"fake wav")

    monkeypatch.setattr(voice.subprocess, "run", fake_run)
    outputs = voice.synthesize_voice_script(script, tmp_path / "out")

    assert [path.name for path in outputs] == ["daniel_01.wav", "ethan_01.wav"]
    assert all(path.is_file() for path in outputs)


def test_synthesize_voice_script_requires_local_model(tmp_path: Path, monkeypatch):
    script = tmp_path / "lines.json"
    script.write_text(json.dumps({
        "lines": [{"id": "line", "model": "missing.onnx", "text": "Hello"}]
    }), encoding="utf-8")
    monkeypatch.setattr(voice.shutil, "which", lambda _: "piper")

    with pytest.raises(FileNotFoundError, match="Piper model not found"):
        voice.synthesize_voice_script(script, tmp_path / "out")
