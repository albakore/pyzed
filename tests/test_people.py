"""The People section of both READMEs matches docs/src/data/people.json (scripts/people.py)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_the_readme_lists_the_people_in_the_data_file():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "people.py"), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout


def test_every_contribution_points_to_an_issue_or_a_pull_request():
    data = json.loads((ROOT / "docs" / "src" / "data" / "people.json").read_text(encoding="utf-8"))
    for person in data["contributors"]:
        assert person["login"] and person["contributions"]
        for item in person["contributions"]:
            assert item["kind"] in ("issue", "pr")
            assert isinstance(item["number"], int) and item["title"]
