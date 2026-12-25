import pytest
from silent_frequency.config import Settings

def test_default_mode_is_dry_run(monkeypatch):
    monkeypatch.delenv("SF_DRY_RUN", raising=False)
    assert Settings.from_env().dry_run is True

def test_upload_is_blocked_in_dry_run():
    settings = Settings(dry_run=True, youtube_client_id="x", youtube_client_secret="y", youtube_refresh_token="z")
    with pytest.raises(ValueError, match="SF_DRY_RUN"):
        settings.validate_upload()
