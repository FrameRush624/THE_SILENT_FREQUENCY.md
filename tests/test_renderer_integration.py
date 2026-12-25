import shutil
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

    plan = RenderPlan(
        width=320,
        height=180,
        fps=10,
        scenes=(RenderScene("CI render test", image, 1.0),),
        missing=(),
    )
    output = render_video(plan, tmp_path / "rendered.mp4")

    assert output.is_file()
    assert output.stat().st_size > 1000
