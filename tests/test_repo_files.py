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


def test_agents_md_runs_the_tests_the_way_ci_does():
    """AGENTS.md lists the same time zones, Pythons and MCP SDK as CI, so a local run checks what CI checks."""
    import re
    ci = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    zones = set(re.findall(r'tz: "([^"]+)"', ci))
    pythons = set(re.findall(r'python: "([^"]+)"', ci))
    assert zones == {"UTC", "Asia/Kolkata", "America/Los_Angeles"} and pythons == {"3.12", "3.9"}
    assert "for tz in UTC Asia/Kolkata America/Los_Angeles; do" in agents
    assert "TZ=$tz uvx --python 3.12 --with 'mcp>=2,<3' pytest -q" in agents
    assert "TZ=UTC uvx --python 3.9 pytest -q" in agents
    assert "--with 'mcp>=2,<3'" in ci                       # the SDK CI installs is the one AGENTS.md names
    # no install commands in repo files: the Hermes catalog's scanner flags them
    for name in ("AGENTS.md", "README.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "sudo" not in text and "pip install" not in text, name
    assert "[AGENTS.md](AGENTS.md)" in (ROOT / "README.md").read_text(encoding="utf-8")
