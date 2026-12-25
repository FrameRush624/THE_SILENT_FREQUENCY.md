"""Command-line entry point."""
import argparse
from pathlib import Path

from .asset_tools import export_prompt_sheet\nfrom .audit import audit_episode, format_audit_report
from .config import Settings
from .continuity import validate_canon
from .renderer import load_render_plan, render_video
from .subtitles import generate_srt


def main() -> int:
    parser = argparse.ArgumentParser(prog="silent-frequency")
    parser.add_argument("command", choices=["validate", "status", "render", "prompts", "audit"], nargs="?", default="status")
    parser.add_argument("--manifest", default="content/episodes/season_01_episode_01.json")
    parser.add_argument("--output", default="renders/season_01_episode_01.mp4")\n    parser.add_argument("--report", default="production/season_01_episode_01_readiness.md")
    parser.add_argument("--format", choices=["landscape", "vertical"], default="landscape")
    parser.add_argument("--execute", action="store_true", help="perform rendering; otherwise only show the plan")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.command == "status":
        print(f"Environment: {settings.environment}")
        print(f"Mode: {'DRY RUN' if settings.dry_run else 'LIVE'}")
        print("Publishing: disabled in M1")
        return 0
    if args.command == "audit":\n        report = audit_episode(\n            "content/episodes/season_01_episode_01.json",\n            "content/episodes/season_01_episode_01_asset_plan.json",\n        )\n        rendered = format_audit_report(report)\n        report_path = Path(args.report)\n        report_path.parent.mkdir(parents=True, exist_ok=True)\n        report_path.write_text(rendered, encoding="utf-8")\n        print(rendered)\n        print(f"Report saved: {report_path}")\n        return 0 if report["ready_to_render"] else 2\n    if args.command == "prompts":
        output = export_prompt_sheet(
            "content/episodes/season_01_episode_01_asset_plan.json",
            "production/season_01_episode_01_prompt_sheet.md",
        )
        print(f"Prompt sheet exported: {output}")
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
