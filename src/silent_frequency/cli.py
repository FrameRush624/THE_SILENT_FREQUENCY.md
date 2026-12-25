"""Command-line entry point."""
import argparse
from .config import Settings
from .continuity import validate_canon

def main() -> int:
    parser = argparse.ArgumentParser(prog="silent-frequency")
    parser.add_argument("command", choices=["validate", "status"], nargs="?", default="status")
    args = parser.parse_args()
    settings = Settings.from_env()
    if args.command == "status":
        print(f"Environment: {settings.environment}")
        print(f"Mode: {'DRY RUN' if settings.dry_run else 'LIVE'}")
        print("Publishing: disabled in M1")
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
