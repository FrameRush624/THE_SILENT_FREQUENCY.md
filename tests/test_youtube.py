from pathlib import Path

import pytest

from silent_frequency.config import Settings
from silent_frequency.youtube import upload_video


def test_public_upload_requires_explicit_confirmation(tmp_path: Path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    settings = Settings(dry_run=False, youtube_client_id="id", youtube_client_secret="secret", youtube_refresh_token="token")
    with pytest.raises(ValueError, match="Public upload blocked"):
        upload_video(video, {"title": "Title", "description": "Description"}, settings, privacy_status="public")


def test_upload_rejects_missing_video_before_api_access(tmp_path: Path):
    settings = Settings(dry_run=False, youtube_client_id="id", youtube_client_secret="secret", youtube_refresh_token="token")
    with pytest.raises(FileNotFoundError, match="Video file not found"):
        upload_video(tmp_path / "missing.mp4", {"title": "Title", "description": "Description"}, settings)


def test_upload_stays_blocked_when_dry_run_enabled(tmp_path: Path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    settings = Settings(dry_run=True, youtube_client_id="id", youtube_client_secret="secret", youtube_refresh_token="token")
    with pytest.raises(ValueError, match="SF_DRY_RUN"):
        upload_video(video, {"title": "Title", "description": "Description"}, settings)
