"""Files at the repo root that directories and GitHub read."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_glama_json_names_the_maintainer():
    data = json.loads((ROOT / "glama.json").read_text(encoding="utf-8"))
    assert data["$schema"] == "https://glama.ai/mcp/schemas/server.json"
    assert data["maintainers"] == ["jai-srinivas"]       # GitHub usernames; keeps the Glama claim after a transfer


def test_the_dashboard_is_left_out_of_the_language_count():
    lines = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "web/index.html linguist-detectable=false" in lines
