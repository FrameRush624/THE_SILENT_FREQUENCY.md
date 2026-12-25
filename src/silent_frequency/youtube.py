"""YouTube Data API uploader with private-by-default safety controls."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import Settings


SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def _build_youtube_service(settings: Settings):
    settings.validate_upload()
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError(
            "YouTube upload dependencies are missing. Install the optional 'youtube' extra."
        ) from exc
    credentials = Credentials(
        token=None,
        refresh_token=settings.youtube_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.youtube_client_id,
        client_secret=settings.youtube_client_secret,
        scopes=SCOPES,
    )
    credentials.refresh(Request())
    return build("youtube", "v3", credentials=credentials)


def upload_video(
    video_path: str | Path,
    metadata: dict[str, Any],
    settings: Settings,
    privacy_status: str = "private",
    captions_path: str | Path | None = None,
    confirm_publication: bool = False,
) -> dict[str, str]:
    settings.validate_upload()
    if privacy_status not in {"private", "unlisted", "public"}:
        raise ValueError("privacy_status must be private, unlisted, or public")
    if privacy_status == "public" and not confirm_publication:
        raise ValueError("Public upload blocked. Pass explicit confirmation to publish publicly.")
    video = Path(video_path)
    if not video.is_file():
        raise FileNotFoundError(f"Video file not found: {video}")
    title = str(metadata.get("title", "")).strip()
    description = str(metadata.get("description", "")).strip()
    if not title or not description:
        raise ValueError("metadata must contain non-empty title and description")

    try:
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError(
            "YouTube upload dependencies are missing. Install the optional 'youtube' extra."
        ) from exc

    service = _build_youtube_service(settings)
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": metadata.get("tags", []),
            "categoryId": str(metadata.get("category_id", "24")),
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }
    request = service.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True),
        notifySubscribers=False,
    )
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = str(response.get("id", ""))
    if not video_id:
        raise RuntimeError(f"YouTube upload response did not contain a video ID: {response}")

    caption_result = ""
    if captions_path is not None:
        captions = Path(captions_path)
        if captions.is_file():
            caption_request = service.captions().insert(
                part="snippet",
                body={"snippet": {
                    "videoId": video_id,
                    "language": str(metadata.get("caption_language", "en")),
                    "name": str(metadata.get("caption_name", "English")),
                    "isDraft": False,
                }},
                media_body=MediaFileUpload(str(captions), mimetype="application/octet-stream", resumable=True),
            )
            caption_response = caption_request.execute()
            caption_result = str(caption_response.get("id", ""))
    return {"video_id": video_id, "caption_id": caption_result}
