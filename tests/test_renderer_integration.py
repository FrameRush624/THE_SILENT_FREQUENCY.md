import shutil
import wave
from pathlib import Path

import pytest

from silent_frequency.renderer import RenderPlan, RenderScene, render_video


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg is not installed")
def test_renderer_creates_playable_mp4_from_generated_ppm(tmp_path: Path):
    image = tmp_path / "frame.ppm"
    width, height = 32, 18
    header = f"P6\n{width} {height}\n255\n".encode("ascii")
    pixels = bytes([90, 90, 90]) * width * height
    image.write_bytes(header + pixels)

    audio = tmp_path / "tone.wav"
    with wave.open(str(audio), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(44100)
        wav.writeframes(b"\\x00\\x00" * 44100)

    plan = RenderPlan(
        width=320,
        height=180,
        fps=10,
        scenes=(
            RenderScene("Scene with audio", image, 1.0, audio),
            RenderScene("Scene with generated silence", image, 1.0),
        ),
        missing=(),
    )
    output = render_video(plan, tmp_path / "rendered.mp4")

    assert output.is_file()
    assert output.stat().st_size > 1000
