"""Environment configuration with safe defaults and no secret leakage."""
from dataclasses import dataclass
import os


def load_env_file(path: str) -> None:
    """Load simple KEY=VALUE secrets without overriding existing environment values."""
    from pathlib import Path

    env_path = Path(path)
    if not env_path.is_file():
        raise FileNotFoundError(f"Environment file not found: {env_path}")
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    dry_run: bool = True
    youtube_client_id: str | None = None
    youtube_client_secret: str | None = None
    youtube_refresh_token: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        raw = os.getenv("SF_DRY_RUN", "true").strip().lower()
        if raw not in {"true", "false", "1", "0", "yes", "no"}:
            raise ValueError("SF_DRY_RUN must be true or false")
        dry_run = raw in {"true", "1", "yes"}
        return cls(
            environment=os.getenv("SF_ENVIRONMENT", "development"),
            dry_run=dry_run,
            youtube_client_id=os.getenv("YT_CLIENT_ID"),
            youtube_client_secret=os.getenv("YT_CLIENT_SECRET"),
            youtube_refresh_token=os.getenv("YT_REFRESH_TOKEN"),
        )

    def validate_upload(self) -> None:
        missing = [name for name, value in (
            ("YT_CLIENT_ID", self.youtube_client_id),
            ("YT_CLIENT_SECRET", self.youtube_client_secret),
            ("YT_REFRESH_TOKEN", self.youtube_refresh_token),
        ) if not value]
        if missing:
            raise ValueError("Upload credentials missing: " + ", ".join(missing))
        if self.dry_run:
            raise ValueError("Upload blocked: SF_DRY_RUN is enabled")
