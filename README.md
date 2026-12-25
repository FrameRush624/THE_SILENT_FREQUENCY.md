# The Silent Frequency
Serialized psychological horror told through recovered CCTV, radio recordings, and classified documents.

**Current stage:** M1 — repository foundation and offline validation.

## Quick start
- Python 3.11+
- FFmpeg (required only for rendering; not needed for unit tests)

```bash
python -m pip install -e ".[dev]"
python -m silent_frequency validate
python -m pytest
```

The default command is a dry-run. No video is uploaded unless a later workflow is explicitly enabled with valid credentials and a deliberate upload flag.

See [THE_SILENT_FREQUENCY.md](THE_SILENT_FREQUENCY.md) for the canonical story bible and technical plan.
