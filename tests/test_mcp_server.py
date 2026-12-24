"""The self-hosted MCP server's tools and dashboard routes.

Needs the MCP SDK; without it these tests are skipped. Run them with:
    uvx --with 'mcp>=2,<3' pytest
"""
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("mcp")
from starlette.testclient import TestClient  # noqa: E402  (installed with the MCP SDK)

ROOT = Path(__file__).resolve().parents[1]
SECRET = "test-secret-that-is-long-enough-123"


def ctx(app="claude-ai"):
    return SimpleNamespace(session=SimpleNamespace(client_params=SimpleNamespace(
        client_info=SimpleNamespace(name=app))))


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setenv("MINDHALL_DB", str(tmp_path / "mind.db"))
    monkeypatch.delenv("MINDHALL_MCP_AGENT_NAME", raising=False)
    monkeypatch.syspath_prepend(str(ROOT))
    sys.modules.pop("mcp_server", None)
    module = importlib.import_module("mcp_server")
    yield module
    sys.modules.pop("mcp_server", None)


@pytest.fixture
def web(server):
    server.add_web_routes(SECRET)
    client = TestClient(server.mcp.streamable_http_app(streamable_http_path=f"/{SECRET}/mcp"))
    return lambda method, path, body=None: client.request(method, f"/{SECRET}/api/{path}", json=body)


def test_tools_take_steps_and_project_memories(server):
    work = server.mindhall_update_work("Mindhall", ctx(), steps=["Record the demo", "Write the post"])
    assert work["steps"] == ["Record the demo", "Write the post"] and "focus" not in work
    note = server.mindhall_add_note("Demo script is in Notion", ctx(), work="Mindhall")
    assert note["work"] == "Mindhall"
    page = server.mindhall_read(ctx("chatgpt"), project="Mindhall")
    assert [n["note"] for n in page["notes"]] == ["Demo script is in Notion"]
    assert server.mindhall_remove("project_notes", note["id"], ctx())["removed"] == note["id"]
    readers = server.mind.everything()["readers"]
    assert [r["by"] for r in readers] == ["ChatGPT"]                  # the reader is named by its app


@pytest.mark.parametrize("reported", ["Cursor", "cursor-vscode", "Grok Build", "grok-build"])
def test_grok_build_signs_with_its_new_name(server, reported):
    server.mindhall_add_note("Prefers short answers", ctx(reported))
    server.mindhall_read(ctx(reported))
    everything = server.mind.everything()
    assert everything["about"][0]["by"] == "Grok Build"
    assert [r["by"] for r in everything["readers"]] == ["Grok Build"]


def test_other_apps_keep_their_names(server):
    names = {"claude-code": "Claude Code", "claude-ai": "Claude", "chatgpt": "ChatGPT", "openai-mcp": "ChatGPT",
             "codex-mcp-client": "Codex", "gemini-cli": "Gemini", "Grok": "Grok"}
    assert {raw: server.app_name(ctx(raw)) for raw in names} == names


def test_an_app_switched_off_as_cursor_stays_off_as_grok_build(server):
    server.mind.set_ai_on("Cursor", False, "You")
    for call in (lambda: server.mindhall_read(ctx("Cursor")),
                 lambda: server.mindhall_add_note("x", ctx("Cursor"))):
        with pytest.raises(server.ToolError):
            call()
    server.mindhall_read(ctx("claude-ai"))                            # other apps aren't affected
    server.mind.set_ai_on("Cursor", True, "You")                      # switched back on under the old name
    server.mindhall_read(ctx("Cursor"))
    server.mind.set_ai_on("Grok Build", False, "You")                 # and the new name has its own switch
    with pytest.raises(server.ToolError):
        server.mindhall_read(ctx("Cursor"))


def test_the_read_tool_offers_setup_on_an_empty_mind(server):
    assert server.mindhall_read(ctx())["setup"].startswith("Mindhall: the user's shared mind is empty")


def test_the_dashboard_routes_cover_projects_restore_and_forget(web):
    assert web("POST", "work", {"name": "Mindhall", "steps": ["A", "B"]}).status_code == 200
    work_id = web("GET", "mind").json()["work"][0]["id"]
    assert web("PATCH", f"work/{work_id}", {"steps": ["B"]}).json()["steps"] == ["B"]
    assert web("POST", "project-note", {"note": "Uses SQLite"}).status_code == 400      # needs a project
    note = web("POST", "project-note", {"work": "Mindhall", "note": "Uses SQLite"}).json()
    assert web("PATCH", f"project-note/{note['id']}", {"note": "Uses SQLite per user"}).status_code == 200
    page = web("GET", f"project/{work_id}").json()
    assert [n["note"] for n in page["notes"]] == ["Uses SQLite per user"]
    assert web("DELETE", f"project-note/{note['id']}").status_code == 200
    gone = web("GET", "mind").json()["deleted"]
    assert [g["label"] for g in gone] == ['"Uses SQLite per user" (Mindhall)']
    assert web("POST", f"restore/{gone[0]['change']}").status_code == 200
    assert web("GET", "mind").json()["deleted"] == []
    note_id = web("GET", "mind").json()["project_notes"][0]["id"]
    web("DELETE", f"project-note/{note_id}")
    removal = web("GET", "mind").json()["deleted"][0]["change"]
    assert web("POST", f"forget/{removal}").json()["forgotten"] == removal
    assert "Uses SQLite" not in web("GET", "mind").text
    assert "Mindhall [Active, next: B]" in web("GET", "context").json()["text"]


def test_the_dashboard_reads_and_sets_the_time_zone(web):
    assert web("GET", "settings").json()["time_zone"] is None
    assert web("PATCH", "settings", {"time_zone": "Asia/Kolkata"}).json()["time_zone"] == "Asia/Kolkata"
    assert web("GET", "mind").json()["settings"]["time_zone"] == "Asia/Kolkata"
    assert web("PATCH", "settings", {"time_zone": "Mars/Olympus"}).status_code == 400
    assert web("PATCH", "settings", {}).status_code == 400
    assert web("GET", "settings").json()["time_zone"] == "Asia/Kolkata"


def test_paused_saving_stops_ai_tools_but_not_the_dashboard(server, web):
    assert web("PATCH", "settings", {"paused": True}).json()["paused"] is True
    with pytest.raises(Exception, match="paused"):
        server.mindhall_add_note("Prefers short answers", ctx())
    assert server.mindhall_read(ctx())["about"] == []                      # reading still works
    assert web("POST", "note", {"note": "Prefers short answers"}).status_code == 200   # you can still edit
    assert web("PATCH", "settings", {"paused": "yes"}).status_code == 400
    web("PATCH", "settings", {"paused": False})
    assert server.mindhall_add_note("Writes in British English", ctx())["note"] == "Writes in British English"


def test_clearing_from_the_dashboard_needs_the_word(web):
    web("POST", "note", {"note": "Prefers short answers"})
    assert web("POST", "clear", {"confirm": "yes"}).status_code == 400
    assert web("GET", "mind").json()["about"] != []
    assert web("POST", "clear", {"confirm": "clear"}).json()["cleared"]["about"] == 1
    assert web("GET", "mind").json()["about"] == []


def test_a_switched_off_app_can_neither_read_nor_save(server, web):
    server.mindhall_update_work("Mindhall", ctx("claude-ai"))
    assert web("POST", "ai-switch", {"name": "ChatGPT", "on": False}).json()["off"] == ["ChatGPT"]
    for call in (lambda: server.mindhall_read(ctx("chatgpt")),
                 lambda: server.mindhall_update_work("Mindhall", ctx("chatgpt"), status="Done"),
                 lambda: server.mindhall_set_date("2026-12-01", ctx("chatgpt"), what="Launch"),
                 lambda: server.mindhall_add_note("Likes short answers", ctx("chatgpt")),
                 lambda: server.mindhall_remove("about", 1, ctx("chatgpt"))):
        with pytest.raises(server.ToolError, match="turned off for this app"):
            call()
    assert [r["by"] for r in server.mind.everything()["readers"]] == []   # its refused read isn't a read
    assert server.mindhall_read(ctx("claude-ai"))["work"]                  # other apps carry on
    entry = web("GET", "mind").json()["changes"][0]
    assert (entry["by"], entry["summary"]) == ("You", "Turned off ChatGPT")
    assert web("POST", "ai-switch", {"name": "ChatGPT", "on": True}).json()["off"] == []
    assert server.mindhall_read(ctx("chatgpt"))["work"]                    # back at once, nothing to reconnect


def test_the_switch_route_checks_its_input_and_needs_the_secret(server, web):
    assert web("POST", "ai-switch", {"name": "ChatGPT", "on": "no"}).status_code == 400
    assert web("POST", "ai-switch", {"name": "  ", "on": False}).status_code == 400
    assert web("POST", "ai-switch", {"on": False}).status_code == 400
    client = TestClient(server.mcp.streamable_http_app(streamable_http_path=f"/{SECRET}/mcp"))
    assert client.post("/wrong-secret/api/ai-switch", json={"name": "ChatGPT", "on": False}).status_code == 404
    assert server.mind.settings()["off"] == []


def test_tools_are_labelled_the_way_the_app_directories_require(server):
    # Claude: read-only, or destructive if it changes or deletes data. ChatGPT: all three set explicitly,
    # and being able to undo doesn't make a change non-destructive.
    import asyncio
    from types import SimpleNamespace
    tools = {t.name: SimpleNamespace(**t.annotations.model_dump(by_alias=True))   # as apps see them on the wire
             for t in asyncio.run(server.mcp.list_tools())}
    for name, a in tools.items():
        assert isinstance(a.readOnlyHint, bool) and isinstance(a.destructiveHint, bool), name
        assert isinstance(a.openWorldHint, bool) and a.title, name
        assert a.readOnlyHint or a.destructiveHint or name == "mindhall_add_note", name   # adding changes nothing existing
    assert tools["mindhall_read"].readOnlyHint is True and tools["mindhall_read"].destructiveHint is False
    for name in ("mindhall_update_work", "mindhall_set_date", "mindhall_remove"):
        assert tools[name].destructiveHint is True, name


def test_the_instructions_describe_saved_facts_and_never_steer_the_ai(server):
    text = server.INSTRUCTIONS.lower()
    assert "is right" not in text and "rule" not in text                  # directory policies on steering an AI
    assert "save only what the user actually said" in text


def test_local_stdio_mode_needs_no_secret(server, monkeypatch):
    monkeypatch.setenv("MINDHALL_MCP_TRANSPORT", "stdio")
    monkeypatch.delenv("MINDHALL_MCP_SECRET", raising=False)
    runs = []
    monkeypatch.setattr(server.mcp, "run", lambda **kw: runs.append(kw))
    server.main()
    assert runs == [{"transport": "stdio"}]                               # no address, no secret, no web page


def test_the_web_server_still_needs_a_secret(server, monkeypatch):
    monkeypatch.delenv("MINDHALL_MCP_TRANSPORT", raising=False)
    monkeypatch.delenv("MINDHALL_MCP_SECRET", raising=False)
    monkeypatch.setattr(server.mcp, "run", lambda **kw: pytest.fail("started without a secret"))
    with pytest.raises(SystemExit, match="MINDHALL_MCP_SECRET"):
        server.main()


def test_an_unknown_transport_is_refused(server, monkeypatch):
    monkeypatch.setenv("MINDHALL_MCP_TRANSPORT", "sse")
    monkeypatch.setattr(server.mcp, "run", lambda **kw: pytest.fail("started an unknown transport"))
    with pytest.raises(SystemExit, match="stdio"):
        server.main()


def test_a_local_app_can_use_the_tools_over_stdio(tmp_path, monkeypatch):
    # End to end, as Claude Desktop, Claude Code or Glama's sandbox would run it.
    import os
    import anyio
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    env = {k: v for k, v in os.environ.items() if not k.startswith("MINDHALL_")}
    env.update(MINDHALL_MCP_TRANSPORT="stdio", MINDHALL_DB=str(tmp_path / "mind.db"))
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp_server.py")], env=env)

    async def session_run():
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                names = {t.name for t in (await session.list_tools()).tools}
                await session.call_tool("mindhall_set_date", {"day": "2026-12-03", "what": "Launch"})
                return names

    names = anyio.run(session_run)
    assert names == {"mindhall_read", "mindhall_update_work", "mindhall_set_date", "mindhall_add_note",
                     "mindhall_remove"}
    monkeypatch.syspath_prepend(str(ROOT))
    import engine
    assert [d["what"] for d in engine.Mind(tmp_path / "mind.db").all_dates(include_past=True)] == ["Launch"]
