"""One-time local OAuth setup for YouTube Data API credentials."""
from __future__ import annotations

from pathlib import Path

from .youtube import SCOPES


def create_local_oauth_env(
    client_secrets_path: str | Path,
    output_path: str | Path = ".env.local",
) -> Path:
    source = Path(client_secrets_path)
    if not source.is_file():
        raise FileNotFoundError(f"Google OAuth client JSON not found: {source}")
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as exc:
        raise RuntimeError(
            "OAuth dependencies are missing. Install the optional 'youtube' extra."
        ) from exc

    flow = InstalledAppFlow.from_client_secrets_file(str(source), scopes=SCOPES)
    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
    )
    if not credentials.refresh_token:
        raise RuntimeError(
            "Google did not return a refresh token. Revoke the app's previous access and repeat OAuth consent."
        )
    content = (
        f'YT_CLIENT_ID="{credentials.client_id}"\n'
        f'YT_CLIENT_SECRET="{credentials.client_secret}"\n'
        f'YT_REFRESH_TOKEN="{credentials.refresh_token}"\n'
        "SF_DRY_RUN=true\n"
    )
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")
    try:
        output.chmod(0o600)
    except OSError:
        pass
    return output
