import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_all_youtube_metadata_files_have_titles_descriptions_and_tags():
    files = sorted((ROOT / "content/youtube").glob("*.json"))
    assert len(files) == 4
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["title"].strip()
        assert data["description"].strip()
        assert data["tags"]
        assert len(data["title"]) <= 100
