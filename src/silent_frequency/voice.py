"""Optional local Piper speech synthesis adapter; no cloud service is used."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


def synthesize_voice_script(
    script_path: str | Path,
    output_dir: str | Path,
    executable: str = "piper",
) -> list[Path]:
    """Synthesize each scripted line using its locally installed Piper ONNX model.

    Model paths in the JSON are resolved relative to the script file.
    """
    script_file = Path(script_path).resolve()
    data: dict[str, Any] = json.loads(script_file.read_text(encoding="utf-8"))
    lines = data.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("voice script must contain a non-empty lines array")
    command = shutil.which(executable)
    if command is None and Path(executable).is_file():
        command = str(Path(executable).resolve())
    if command is None:
        raise RuntimeError("Piper executable not found. Install the free local Piper CLI first.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for index, line in enumerate(lines, start=1):
        if not isinstance(line, dict):
            raise ValueError(f"voice line {index} must be an object")
        text = str(line.get("text", "")).strip()
        model_value = line.get("model")
        line_id = str(line.get("id", f"line_{index:02d}")).strip()
        if not text:
            raise ValueError(f"voice line {index} is missing text")
        if not model_value:
            raise ValueError(f"voice line {index} is missing model")
        if not line_id or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for char in line_id):
            raise ValueError(f"voice line {index} has an unsafe id")
        model = (script_file.parent / str(model_value)).resolve()
        if not model.is_file():
            raise FileNotFoundError(f"Piper model not found for {line_id}: {model}")
        output = destination / f"{line_id}.wav"
        subprocess.run(
            [command, "--model", str(model), "--output_file", str(output)],
            input=text,
            text=True,
            check=True,
            capture_output=True,
        )
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"Piper did not create an audio file for {line_id}")
        outputs.append(output)
    return outputs

def synthesize_espeak_script(
    script_path: str | Path,
    output_dir: str | Path,
    executable: str = "espeak-ng",
) -> list[Path]:
    """Synthesize dialogue with the locally installed, open-source eSpeak NG engine."""
    script_file = Path(script_path).resolve()
    data: dict[str, Any] = json.loads(script_file.read_text(encoding="utf-8"))
    lines = data.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("voice script must contain a non-empty lines array")
    command = shutil.which(executable)
    if command is None and Path(executable).is_file():
        command = str(Path(executable).resolve())
    if command is None:
        raise RuntimeError("eSpeak NG executable not found. Install the free local eSpeak NG package.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for index, line in enumerate(lines, start=1):
        if not isinstance(line, dict):
            raise ValueError(f"voice line {index} must be an object")
        text = str(line.get("text", "")).strip()
        line_id = str(line.get("id", f"line_{index:02d}")).strip()
        voice = str(line.get("voice", "en-us")).strip()
        speed = int(line.get("speed", 140))
        pitch = int(line.get("pitch", 50))
        if not text:
            raise ValueError(f"voice line {index} is missing text")
        if not line_id or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for char in line_id):
            raise ValueError(f"voice line {index} has an unsafe id")
        if not 80 <= speed <= 260:
            raise ValueError(f"voice line {index} speed must be between 80 and 260")
        if not 0 <= pitch <= 99:
            raise ValueError(f"voice line {index} pitch must be between 0 and 99")
        output = destination / f"{line_id}.wav"
        subprocess.run(
            [command, "-v", voice, "-s", str(speed), "-p", str(pitch), "-w", str(output), text],
            check=True,
            capture_output=True,
            text=True,
        )
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"eSpeak NG did not create an audio file for {line_id}")
        outputs.append(output)
    return outputs

