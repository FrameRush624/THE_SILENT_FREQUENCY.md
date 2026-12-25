# The Silent Frequency
Serialized psychological horror told through recovered CCTV, radio recordings, and classified documents.

**Current stage:** M2 — offline image-sequence renderer foundation.

## Quick start
- Python 3.11+
- FFmpeg (required only for actual rendering)

```bash
python -m pip install -e ".[dev]"
python -m silent_frequency validate
python -m pytest
```

## Prepare episode media
Add an `image` path to every scene in the episode JSON. Paths are relative to that JSON file. Optional `audio` paths are also relative to the manifest. Example:

```json
{
  "name": "Unknown Frequency",
  "duration_seconds": 8,
  "image": "../../assets/episode_01/scene_01.jpg",
  "audio": "../../assets/episode_01/scene_01.wav"
}
```

## Render safely
Preview the render plan first (no video is created):

```bash
python -m silent_frequency render --format landscape
python -m silent_frequency render --format vertical
```

To render locally, explicitly set `SF_DRY_RUN=false` and add `--execute`:

```bash
SF_DRY_RUN=false python -m silent_frequency render --format landscape --execute
```

Outputs default to `renders/season_01_episode_01.mp4`; when scenes contain `caption` text, a matching `.srt` subtitle sidecar is written beside the video. Scene durations drive both the video timing and subtitle timing. Shorts use `--format vertical` and a Shorts manifest. FFmpeg must be installed and available on PATH.

**Safety:** Rendering is local and opt-in. This stage does not generate AI images/voices, spend money, or upload/publish to YouTube. YouTube publishing remains disabled.
