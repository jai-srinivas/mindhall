# AGENTS.md

How to work on this repo, for coding agents (Codex, Cursor, Claude Code and others) and for people.

## What this is

Mindhall is one shared memory for every AI a person uses. This repo is the open core (MIT): the engine, the Hermes plugin, the MCP server and the dashboard. The hosted version at getmindhall.com runs this same code, so a bug here reaches paying users.

## Layout

- `engine.py`: all storage and logic, on one SQLite file, with no Hermes imports. Every write goes in the same transaction as its Change Log entry (before and after values), so any change can be undone.
- `__init__.py`, `settings.py`: the Hermes plugin (tools, hooks, `/mindhall`).
- `mcp_server.py`: the MCP server and the dashboard's API. Needs `mcp>=2,<3`.
- `web/index.html`: the whole dashboard, in one file.
- `plugin.yaml`: the plugin manifest. `docs/catalog-entry.yaml` is our copy of the Hermes catalog entry.
- `tests/`: pytest, no Hermes needed. `tests/legacy/` holds older engines, to check old and new copies can share one memory file.

## Test the way CI does

CI (`.github/workflows/tests.yml`) runs four jobs on every pull request. Run the same before you say a change works:

```bash
for tz in UTC Asia/Kolkata America/Los_Angeles; do
  TZ=$tz uvx --python 3.12 --with 'mcp>=2,<3' pytest -q
done
TZ=UTC uvx --python 3.9 pytest -q
```

- **The MCP SDK matters.** Without `mcp>=2,<3`, the MCP server's tests are skipped, so a plain `pytest` can pass without testing `mcp_server.py`.
- **Time zones matter.** "Today", "within 7 days" and "past" depend on the clock, so the suite runs behind, at and ahead of UTC.
- **Python 3.9 matters.** The engine and the plugin must still run on 3.9 for older Hermes setups. The MCP server needs a newer Python, so its tests skip there.

## Rules

1. **Never push to `main`.** One branch per change (`feat/`, `fix/`, `docs/`), each its own pull request. People install from `main`.
2. **Add a test for every fix or feature**, and run the commands above.
3. **Keep `engine.py` compatible with older versions.** Older plugin copies may write to the same memory file, so schema changes must keep working for them. `tests/legacy` checks this.
4. **Keep `plugin.yaml` in exact sync** with the tools and hooks the plugin registers, and with `docs/catalog-entry.yaml`.
5. **The version lives in two places:** `plugin.yaml` and `VERSION` in `engine.py`. A test checks they match.
6. **The plugin uses only public Hermes APIs** (`agent.secret_scope`, `hermes_constants`). Never read `.env` files, never patch Hermes internals.
7. **The dashboard loads nothing from other sites, sends no referrer, and inserts data as text, never as HTML.**
8. **Never commit, log or print a secret**: the MCP secret address, tokens or keys. That includes tests, docs and screenshots.
9. **No admin (root) or package-install commands in repo files.** The Hermes catalog's security scanner flags them. Setup steps belong in the wiki.
10. **Memories are small facts:** 500 characters at most per note, name, step or date label (`MAX_TEXT`).
