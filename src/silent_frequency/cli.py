"""Command-line entry point."""
import argparse
import json
from pathlib import Path

from .asset_tools import export_prompt_sheet
from .audio import generate_sound_pack
from .audio_mix import execute_mix_plan
from .audit import audit_episode, format_audit_report
from .comfyui import generate_from_asset_plan
from .config import Settings
from .continuity import validate_canon
from .renderer import load_render_plan, render_video
from .subtitles import generate_srt
from .voice import synthesize_espeak_script, synthesize_voice_script
from .youtube import upload_video
from .youtube_auth import create_local_oauth_env
from .config import load_env_file


def main() -> int:
    parser = argparse.ArgumentParser(prog="silent-frequency")
    parser.add_argument("command", choices=["validate", "status", "render", "prompts", "shorts-prompts", "generate-sfx", "mix-audio", "voice", "prepare-shorts-audio", "generate-images", "generate-shorts-images", "youtube-auth", "upload", "audit"], nargs="?", default="status")
    parser.add_argument("--manifest", default="content/episodes/season_01_episode_01.json")
    parser.add_argument("--output", default="renders/season_01_episode_01.mp4")
    parser.add_argument("--report", default="production/season_01_episode_01_readiness.md")
    parser.add_argument("--plan", default="content/episodes/season_01_episode_01_asset_plan.json", help="asset-plan JSON used by prompts command")
    parser.add_argument("--prompt-output", default="production/season_01_episode_01_prompt_sheet.md", help="Markdown output path for prompts command")
    parser.add_argument("--audio-output", default="assets/audio/sfx", help="directory for generated offline sound effects")
    parser.add_argument("--mix-plan", default="content/audio/shorts_mix_plan.json", help="JSON plan for offline audio mixing")
    parser.add_argument("--voice-script", default="content/audio/voice_lines.json", help="JSON dialogue script for local Piper synthesis")
    parser.add_argument("--voice-executable", default="piper", help="local voice executable name or path")
    parser.add_argument("--voice-engine", choices=["piper", "espeak-ng"], default="piper", help="offline local voice engine")
    parser.add_argument("--voice-output", default="assets/audio/voices", help="directory for generated dialogue WAV files")
    parser.add_argument("--image-plan", default="content/episodes/season_01_episode_01_asset_plan.json", help="visual asset plan for local ComfyUI generation")
    parser.add_argument("--image-output", default="assets/generated/episode_01", help="directory for generated scene images")
    parser.add_argument("--checkpoint", default="", help="locally installed ComfyUI checkpoint filename")
    parser.add_argument("--comfy-url", default="http://127.0.0.1:8188", help="local ComfyUI server URL")
    parser.add_argument("--format", choices=["landscape", "vertical"], default="landscape")
    parser.add_argument("--execute", action="store_true", help="perform rendering; otherwise only show the plan")
    parser.add_argument("--env-file", default=".env.local", help="local secrets file; never commit this file")
    parser.add_argument("--oauth-client", default="client_secret.json", help="Google OAuth Desktop client JSON")
    parser.add_argument("--metadata", default="content/youtube/metadata_episode_01.json", help="YouTube metadata JSON")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    parser.add_argument("--confirm-public", action="store_true", help="explicitly confirm public publication")
    args = parser.parse_args()
    if args.command in {"upload", "youtube-auth"} and Path(args.env_file).is_file():
        load_env_file(args.env_file)
    settings = Settings.from_env()
    if args.command == "status":
        print(f"Environment: {settings.environment}")
        print(f"Mode: {'DRY RUN' if settings.dry_run else 'LIVE'}")
        print("Publishing: disabled in M1")
        return 0
    if args.command == "youtube-auth":
        output = create_local_oauth_env(args.oauth_client, args.env_file)
        print(f"Local OAuth credentials saved to: {output}")
        print("Keep this file private and never commit it.")
        return 0
    if args.command == "upload":
        metadata_path = Path(args.metadata)
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        result = upload_video(
            args.output, metadata, settings,
            privacy_status=args.privacy,
            captions_path=Path(args.output).with_suffix(".srt"),
            confirm_publication=args.confirm_public,
        )
        print(f"Uploaded video ID: {result['video_id']}")
        print(f"Privacy: {args.privacy}")
        if result.get("caption_id"):
            print(f"Caption track ID: {result['caption_id']}")
        return 0
    if args.command == "audit":
        report = audit_episode(
            "content/episodes/season_01_episode_01.json",
            "content/episodes/season_01_episode_01_asset_plan.json",
        )
        rendered = format_audit_report(report)
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(rendered, encoding="utf-8")
        print(rendered)
        print(f"Report saved: {report_path}")
        return 0 if report["ready_to_render"] else 2
    if args.command == "prompts":
        output = export_prompt_sheet(
            args.plan,
            args.prompt_output,
        )
        print(f"Prompt sheet exported: {output}")
        return 0
    if args.command == "shorts-prompts":
        jobs = [
            ("content/shorts/short_01_camera_09_asset_plan.json", "production/short_01_camera_09_prompts.md"),
            ("content/shorts/short_02_the_voice_asset_plan.json", "production/short_02_the_voice_prompts.md"),
            ("content/shorts/short_03_subject_017_asset_plan.json", "production/short_03_subject_017_prompts.md"),
        ]
        for plan_path, output_path in jobs:
            output = export_prompt_sheet(plan_path, output_path)
            print(f"Prompt sheet exported: {output}")
        return 0
    if args.command == "generate-sfx":
        outputs = generate_sound_pack(args.audio_output)
        for output in outputs:
            print(f"Sound effect generated: {output}")
        return 0
    if args.command == "mix-audio":
        outputs = execute_mix_plan(args.mix_plan)
        for output in outputs:
            print(f"Scene audio mixed: {output}")
        return 0
    if args.command == "voice":
        synthesize = synthesize_voice_script if args.voice_engine == "piper" else synthesize_espeak_script
        outputs = synthesize(args.voice_script, args.voice_output, executable=args.voice_executable)
        for output in outputs:
            print(f"Dialogue generated: {output}")
        return 0
    if args.command == "prepare-shorts-audio":
        sfx = generate_sound_pack(args.audio_output)
        print(f"Generated {len(sfx)} original sound effects.")
        synthesize = synthesize_voice_script if args.voice_engine == "piper" else synthesize_espeak_script
        voices = synthesize(args.voice_script, args.voice_output, executable=args.voice_executable)
        print(f"Generated {len(voices)} dialogue WAV files.")
        mixes = execute_mix_plan(args.mix_plan)
        print(f"Created {len(mixes)} scene audio mixes.")
        return 0
    if args.command == "generate-images":
        if not args.checkpoint:
            print("Missing --checkpoint. Use a locally installed model with a license that permits your intended use.")
            return 2
        outputs = generate_from_asset_plan(
            args.image_plan, args.image_output, args.checkpoint,
            video_format=args.format, base_url=args.comfy_url,
        )
        for output in outputs:
            print(f"Scene image generated: {output}")
        return 0
    if args.command == "generate-shorts-images":
        if not args.checkpoint:
            print("Missing --checkpoint. Use a locally installed model with a license that permits your intended use.")
            return 2
        jobs = [
            ("content/shorts/short_01_camera_09_asset_plan.json", "assets/generated/short_01_camera_09"),
            ("content/shorts/short_02_the_voice_asset_plan.json", "assets/generated/short_02_the_voice"),
            ("content/shorts/short_03_subject_017_asset_plan.json", "assets/generated/short_03_subject_017"),
        ]
        for plan_path, output_dir in jobs:
            outputs = generate_from_asset_plan(
                plan_path, output_dir, args.checkpoint,
                video_format="vertical", base_url=args.comfy_url,
            )
            for output in outputs:
                print(f"Short image generated: {output}")
        return 0
    if args.command == "render":
        plan = load_render_plan(args.manifest, args.format)
        print(f"Format: {plan.width}x{plan.height} at {plan.fps} fps")
        print(f"Scenes: {len(plan.scenes)}")
        for scene in plan.scenes:
            print(f"- {scene.name}: {scene.duration:g}s | image={scene.image}")
        if plan.missing:
            print("Missing media:")
            for path in plan.missing:
                print(f"- {path}")
            return 2
        captions = generate_srt(args.manifest)
        subtitle_path = Path(args.output).with_suffix(".srt")
        if captions:
            print(f"Caption sidecar: {subtitle_path}")
        else:
            print("No scene captions found in manifest.")
        if not args.execute:
            print("Dry plan only. Add --execute to render after supplying all scene images.")
            return 0
        if settings.dry_run:
            print("Rendering blocked: SF_DRY_RUN is enabled. Set it to false locally for an explicit render.")
            return 3
        result = render_video(plan, args.output)
        if captions:
            subtitle_path.parent.mkdir(parents=True, exist_ok=True)
            subtitle_path.write_text(captions, encoding="utf-8")
        print(f"Rendered: {result}")
        if captions:
            print(f"Captions: {subtitle_path}")
        return 0
    findings = validate_canon()
    if findings:
        for finding in findings:
            print(f"ERROR [{finding.code}] {finding.message}")
        return 1
    print("Canon validation passed.")
    print("Mode:", "DRY RUN" if settings.dry_run else "LIVE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
