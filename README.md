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

## Check production readiness
Run a consistency and asset audit across the episode script and visual plan:

```bash
python -m silent_frequency audit
```

The audit checks scene IDs and names, prompt coverage, camera/audio cues, durations, and the existence of referenced image/audio files. It writes a Markdown report to `production/season_01_episode_01_readiness.md`. It exits with code `2` while blocking issues remain; that is expected until the scene images are supplied.

## Export the production prompt sheet
Generate one copy-ready Markdown document containing all 12 visual prompts, camera directions, global continuity rules, and audio cues:

```bash
python -m silent_frequency prompts
```

The output is written to `production/season_01_episode_01_prompt_sheet.md`. This is a text production brief; it does not generate images or audio.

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


## Shorts production prompt sheets

Each of the first three Shorts now has a vertical 9:16 visual and sound-design asset plan:
- `content/shorts/short_01_camera_09_asset_plan.json`
- `content/shorts/short_02_the_voice_asset_plan.json`
- `content/shorts/short_03_subject_017_asset_plan.json`

Export a copy-ready prompt sheet for any Short with the reusable CLI options:

```bash
python -m silent_frequency prompts --plan content/shorts/short_01_camera_09_asset_plan.json --prompt-output production/short_01_camera_09_prompts.md
python -m silent_frequency prompts --plan content/shorts/short_02_the_voice_asset_plan.json --prompt-output production/short_02_the_voice_prompts.md
python -m silent_frequency prompts --plan content/shorts/short_03_subject_017_asset_plan.json --prompt-output production/short_03_subject_017_prompts.md
```

These plans are production instructions, not rendered media. Text overlays, timestamps, captions and end cards are intentionally reserved for editing so generated images do not contain misspelled text.


## Timed Shorts render manifests

The first three Shorts now have vertical render timelines with caption sidecars:
- `content/shorts/render_manifests/short_01_camera_09.json` — 35 seconds
- `content/shorts/render_manifests/short_02_the_voice.json` — 35 seconds
- `content/shorts/render_manifests/short_03_subject_017.json` — 40 seconds

Preview each render plan (this does not create a video):

```bash
python -m silent_frequency render --manifest content/shorts/render_manifests/short_01_camera_09.json --format vertical --output renders/short_01_camera_09.mp4
python -m silent_frequency render --manifest content/shorts/render_manifests/short_02_the_voice.json --format vertical --output renders/short_02_the_voice.mp4
python -m silent_frequency render --manifest content/shorts/render_manifests/short_03_subject_017.json --format vertical --output renders/short_03_subject_017.mp4
```

The referenced PNGs are deliberate asset slots under `assets/shorts/`; rendering stays blocked until those actual image files exist. The commands also create matching SRT sidecars after media is supplied.


Export all three Shorts prompt sheets in one command:

```bash
python -m silent_frequency shorts-prompts
```

This writes the three Markdown production briefs into `production/` without calling any external service.


## Generate original sound effects for free

The project includes a Python-standard-library sound generator. It creates original WAV files locally; no external audio API, paid library, or subscription is involved.

```bash
python -m silent_frequency generate-sfx
```

The command writes six reusable mono WAV effects to `assets/audio/sfx/`: radio static, fluorescent hum, low-frequency drone, CCTV alert beep, analog glitch, and apartment room tone. These are sound-design layers, not character dialogue or final mixes.


## Local dialogue synthesis (optional, free)

Dialogue can be synthesized offline with the open-source Piper CLI. Install Piper locally and download an ONNX voice model plus its matching JSON config. Check the individual voice model card before using it in monetized YouTube content; voice licenses can differ.

The dialogue list is in `content/audio/voice_lines.json`. Replace the placeholder model path in `content/audio/voice_lines.json` with a locally installed ONNX voice model whose complete training-data license chain permits commercial YouTube use, then run:

```bash
python -m silent_frequency voice
```

The generated WAV files are written to `assets/audio/voices/`. No cloud TTS endpoint or paid API is used. Piper installation: https://github.com/OHF-Voice/piper1-gpl. Read its voice licensing guide before choosing a model: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md. Do not assume that a freely downloadable model is commercially licensed.


## Character-specific offline voice direction

The dialogue script stores a separate eSpeak NG voice, speaking rate, and pitch for each character. This gives the offline preview pass distinct character profiles without a cloud TTS service. The Camera 09 warning uses a slower, lower-pitched voice profile. These are synthetic scratch voices, not final human performances; listen to the WAVs and adjust the profiles before release.

eSpeak NG preview synthesis is available with:

```bash
python -m silent_frequency voice --voice-engine espeak-ng --voice-executable espeak-ng
```

Piper remains an optional alternative when a locally installed ONNX voice model has a verified license suitable for the intended YouTube use. Do not publish a voice model until its license is checked.

## Build the Shorts scene audio mixes

After generating the sound pack and dialogue WAVs, combine them into per-scene audio tracks:

```bash
python -m silent_frequency mix-audio --mix-plan content/audio/shorts_mix_plan.json
```

The mix plan creates 12 WAV files under `assets/audio/scenes/` and the three vertical render manifests already point to those files. Run the render-plan commands above after adding the matching scene images.


To run the three audio stages together after Piper and a properly licensed local voice model are installed, use:

```bash
python -m silent_frequency prepare-shorts-audio
```

This generates the procedural sound pack, synthesizes the dialogue list, then builds all 12 scene mixes. It does not render video or publish anything.


## Local image generation (no paid API)

For actual scene stills, the project can connect to a ComfyUI server running on your own PC. ComfyUI and the model run locally; the project sends prompts to `http://127.0.0.1:8188` and saves returned PNGs into the repository's ignored `assets/generated/` folders. No hosted image-generation API is called.

1. Install ComfyUI locally and place a compatible checkpoint in its `models/checkpoints/` folder.
2. Check the checkpoint's license before using it in public or monetized videos.
3. Start ComfyUI with its local server enabled.
4. Generate the Episode 1 landscape images:

```bash
python -m silent_frequency generate-images --checkpoint YOUR_LOCAL_CHECKPOINT.safetensors --format landscape
```

5. Generate the 12 images for the first three vertical Shorts:

```bash
python -m silent_frequency generate-shorts-images --checkpoint YOUR_LOCAL_CHECKPOINT.safetensors
```

The image adapter uses ComfyUI's local `/prompt`, `/history/{prompt_id}`, and `/view` API routes. Generation speed and quality depend on your PC and chosen model. The project does not download a model automatically or assume that a model is commercially licensed.


## YouTube upload (explicit, private by default)

The project includes an optional official YouTube Data API uploader. It is not run by CI and never publishes automatically.

1. Install the optional client: `python -m pip install -e ".[youtube]"`.
2. In Google Cloud, create a Desktop App OAuth client for the YouTube Data API and save its JSON locally as `client_secret.json`. Never commit it.
3. Run `python -m silent_frequency youtube-auth` and complete Google's browser consent. This creates a local `.env.local` file containing the refresh token. Keep it private.
4. After the video and captions exist, set `SF_DRY_RUN=false` in your local environment file, then run an explicit private upload:

```bash
python -m silent_frequency upload --output renders/season_01_episode_01.mp4 --privacy private
```

Public publication requires both `--privacy public` and `--confirm-public`. Do not use those flags unless public release has been specifically approved. The upload command is never called by GitHub Actions. YouTube API quota and account eligibility still apply; this project does not pay for quota or services.


## Cloud-first, zero-cost Shorts builder (no PC setup)

The project now includes a GitHub Actions renderer that runs on GitHub-hosted Ubuntu. It creates three original vertical analog-horror Shorts using procedural Pillow artwork, FFmpeg motion, procedural ambience, and eSpeak NG scratch dialogue. It does not call a paid API, require a local PC/GPU, or need an account with an image-generation provider.

Run it from **GitHub → Actions → Build The Silent Frequency Shorts → Run workflow**. When the run finishes, download the `silent-frequency-shorts` artifact from the run page. The artifact contains:
- `camera_09.mp4`
- `the_voice.mp4`
- `subject_017.mp4`

The workflow also runs after relevant renderer changes are pushed to `main`. GitHub-hosted runners have time, storage, and usage limits; this is a deliberately lightweight graphic analog-horror style, not photorealistic 3D. The generated eSpeak voices are scratch narration and should be reviewed before public release. Artifacts expire after seven days, so download finished outputs in time. The workflow does not publish to YouTube.
