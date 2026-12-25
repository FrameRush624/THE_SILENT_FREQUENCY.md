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

## Episode 1 visual and sound blueprint
`content/episodes/season_01_episode_01_asset_plan.json` contains 12 scene-specific image prompts, camera directions, continuity rules, negative prompts, and sound cue notes. Use the global visual rules for every generated image. Keep text out of generated images; add timestamps, archive labels, and dialogue in post-production. The blueprint is a production guide, not generated media.

## Check production readiness\nRun a consistency and asset audit across the episode script and visual plan:\n\n```bash\npython -m silent_frequency audit\n```\n\nThe audit checks scene IDs and names, prompt coverage, camera/audio cues, durations, and the existence of referenced image/audio files. It writes a Markdown report to `production/season_01_episode_01_readiness.md`. It exits with code `2` while blocking issues remain; that is expected until the scene images are supplied.\n\n## Export the production prompt sheet\nGenerate one copy-ready Markdown document containing all 12 visual prompts, camera directions, global continuity rules, and audio cues:\n\n```bash\npython -m silent_frequency prompts\n```\n\nThe output is written to `production/season_01_episode_01_prompt_sheet.md`. This is a text production brief; it does not generate images or audio.\n\n## Render safely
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
