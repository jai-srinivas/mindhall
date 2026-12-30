<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/mark/mindhall-mark-white.svg">
    <img src="brand/mark/mindhall-mark-black.svg" alt="Mindhall logo" width="72">
  </picture>
</p>

<h1 align="center">Mindhall: shared memory for ChatGPT, Claude and every AI</h1>

<p align="center">
  <strong>Tell one AI. They all know.</strong><br>
  One memory that ChatGPT, Claude, Claude Code, Grok Build, Codex, Grok and Hermes Agent all read and write.<br>
  An open-source MCP memory server where every change is signed by the AI that made it, and you can undo any of them.
</p>

<p align="center">
  <a href="https://getmindhall.com">Website</a> ·
  <a href="https://getmindhall.com/docs/">Docs</a> ·
  <a href="https://getmindhall.com/integrations/">Integrations</a> ·
  <a href="https://discord.gg/WU78SjbYCC">Discord</a> ·
  <a href="https://x.com/getmindhall">X</a>
</p>

<p align="center">
  <a href="https://github.com/jai-srinivas/mindhall/releases"><img src="https://img.shields.io/github/v/release/jai-srinivas/mindhall?label=release&color=0A0A0C" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0A0A0C" alt="MIT license"></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/dashboard-dark.png">
    <img src="docs/images/dashboard-light.png" alt="The Mindhall dashboard: what needs your attention, the dates coming up, the latest changes signed by the AI that made each one, which AIs have read the newest change, projects in motion, and this week's activity by AI">
  </picture>
</p>

Every AI app keeps its own memory of you. Tell Claude your launch moved and ChatGPT still has the old date. Claude Code never heard about it at all. So you repeat the same context to every AI, and they still disagree.

Mindhall keeps them in sync with one memory they all share: who you are, your projects, your dates and the rules you want followed. Any connected AI can read it and save to it. Every change is signed, so you can always see which AI changed what, and undo it.

```
Latest changes
  10:26  Claude Code: Added note to Newsletter: send with Buttondown
  10:15  ChatGPT: Moved Launch from 2026-11-20 to 2026-11-22
  09:28  Claude: Added Launch on 2026-11-20
```

## Quick start

### Hosted: nothing to install

1. Sign up at [app.getmindhall.com](https://app.getmindhall.com) with email or Google. It's free for two AIs, and every new account starts with 7 days of Pro, no card needed.
2. In ChatGPT, install Mindhall from the [plugin directory](https://chatgpt.com/plugins/plugin_asdk_app_6b0592ee05bc81919a9f021c525becf6). In each other AI app, add Mindhall as a custom connector with this address:
   ```
   https://mcp.getmindhall.com/mcp
   ```
3. Sign in when the app asks, choose **Read and change** or **Read only**, and select **Allow**.
4. Ask it "What's in my Mindhall?", tell it something, then ask a different AI about it.

Step-by-step guides for every app are in the [docs](https://getmindhall.com/docs/).

### Self-hosted: free and open source

Run Mindhall on your own machine. It comes as a Hermes Agent plugin, plus an optional MCP server that connects your other AI apps and serves the dashboard. See [Self-hosting](#self-hosting).

## Works with

These guides are for the hosted version. For your own server, see [Self-hosting](#self-hosting).

| App | How it connects | Guide |
| --- | --- | --- |
| ChatGPT | [In ChatGPT's plugin directory](https://chatgpt.com/plugins/plugin_asdk_app_6b0592ee05bc81919a9f021c525becf6): install, then sign in | [Connect ChatGPT](https://getmindhall.com/integrations/chatgpt/) |
| Claude | Custom connector on the web or desktop, then on your phone too | [Connect Claude](https://getmindhall.com/integrations/claude/) |
| Claude Code | One command, then sign in with `/mcp` | [Connect Claude Code](https://getmindhall.com/integrations/claude-code/) |
| Grok Build (formerly Cursor) | One entry in `mcp.json` | [Docs: Grok Build](https://getmindhall.com/docs/#cursor) |
| Codex | One command, then `codex mcp login` | [Docs: Codex](https://getmindhall.com/docs/#codex) |
| Grok | Custom connector, in Grok under Settings → Connect Apps | [Connect Grok](https://getmindhall.com/integrations/grok/) |
| Hermes Agent | The Mindhall plugin | [Install the Hermes plugin](#install-the-hermes-plugin) |
| Any other MCP app | Custom connector with sign-in | [Docs: other apps](https://getmindhall.com/docs/#other) |

**Claude Code:**

```bash
claude mcp add --transport http --scope user mindhall https://mcp.getmindhall.com/mcp
```

Then type `/mcp` in Claude Code, choose mindhall and sign in.

**Grok Build (formerly Cursor):** add this to `~/.cursor/mcp.json`. Mindhall then appears under **Customize** in the sidebar; sign in when Grok Build asks.

```json
{
  "mcpServers": {
    "mindhall": { "url": "https://mcp.getmindhall.com/mcp" }
  }
}
```

**Codex:**

```bash
codex mcp add mindhall --url https://mcp.getmindhall.com/mcp
codex mcp login mindhall
```

## How shared memory works

Mindhall keeps short, clear facts in four rooms:

| Room | Holds |
| --- | --- |
| About you | Who you are, how you work, the rules every AI follows |
| Projects | Your projects, clients or courses: where each one stands, up to 3 next steps and its own memories |
| Dates | Every deadline, launch and appointment |
| Change Log | Every change, which AI made it, and when |

- **Every AI uses the same five MCP tools:** `mindhall_read`, `mindhall_update_work`, `mindhall_set_date`, `mindhall_add_note` and `mindhall_remove`.
- **Small facts, not documents.** Each memory is capped at 500 characters, so every AI gets the same clear facts instead of a pile of notes.
- **One date, never two.** "Launch moved to Nov 22" moves the existing Launch date instead of adding a second, conflicting one. Dates are matched within their project, so two projects can each have their own Launch.
- **It saves only what you ask.** Your AIs save what you tell them to. Mindhall never reads your chat history or your code.
- **It works alongside built-in memory.** Mindhall doesn't replace ChatGPT's or Claude's own memory, or a Hermes memory provider like Honcho or Mem0. It's the one place they all check, so they stop disagreeing.
- **Hermes agents get it every turn.** With the plugin, each Hermes turn starts with a short Mindhall block: about you, your active projects with their next steps, the next two weeks of dates, anything removed in the last two weeks (so the agent stops using it) and the latest changes. If Mindhall and the agent's own memory disagree, Mindhall wins. If the mind can't be read, the turn goes ahead without it.

## See, edit and undo what your AIs remember

The dashboard shows your memory as simple tables. On the hosted version it's at [app.getmindhall.com](https://app.getmindhall.com). On your own server it's at `https://<your-address>/<your-secret>/`.

- **Overview** leads with what changed since you last looked, then what's coming up and what's in progress.
- **Projects, Dates and About you** are tables: click any cell to edit it, add rows at the bottom, delete with ×. Each project opens as its own page with its next steps, memories, dates and history.
- **Activity** shows every change and who made it, updating live as your AIs work.
- **Undo** any change, whether an AI or you made it. Undos are signed changes too, so they can be undone.
- **Recently deleted** keeps removed items, with **Restore**. **Forget for good** erases an item's text from the history instead.
- **Connected AIs** shows when each AI last read your memory and whether it has seen your latest changes, plus the exact block your Hermes agents get each turn.
- **Switch any AI off** and it can't read or change anything until you switch it back on. **Pause saving** stops every AI from saving while they can still read.
- **Download everything**: every memory, project and date, with the full history of who changed what.
- On the hosted version you can also set any app to **Read only**, or disconnect it straight away.

## Mindhall compared with other ways to share memory

| | What it does | Shared across your AI apps? |
| --- | --- | --- |
| Built-in memory in ChatGPT or Claude | Helps one assistant remember you | No, each app keeps its own |
| Importing memory into another app | Copies your memories once | Only until they drift apart again |
| Memory layers for developers (Mem0, Zep, Letta, Honcho) | Long-term recall for agents you build | Inside the apps you build |
| **Mindhall** | One memory your AI apps all read and write, with a signed history and undo | **Yes, live** |

## FAQ

### Can ChatGPT and Claude share the same memory?

Not on their own. Each keeps its own memory. Mindhall is one memory both read and write, so what you tell one, the other knows.

### Isn't that what importing my memory does?

Importing copies your memories once. After that the two drift apart again. Mindhall stays shared, so there's nothing to copy.

### Does it work with Claude Code, Grok Build (formerly Cursor) and Codex?

Yes. They connect over MCP the same way as ChatGPT and Claude, and all of them read and write the same memory. Keep instructions for one repository in CLAUDE.md or AGENTS.md, and use Mindhall for what every AI should know: projects, next steps, dates and decisions.

### Does it replace the memory in ChatGPT or Claude?

No, it works alongside it. Mindhall is the one place they all check, so they stop disagreeing with each other.

### What if an AI saves something wrong?

You see which AI saved it and when. Press Undo, and every AI gets the correction.

### Can I switch it off for one AI?

Yes. Each connected AI has an on/off switch. While it's off, it can't read or change anything, and you can switch it back on at any time.

### Is it free?

The code is open source under the MIT license, and running it on your own server is free. The hosted version has a free plan for two connected AIs, and Pro for unlimited AIs and full history. See [pricing](https://getmindhall.com/#pricing).

### Where is my memory stored?

Self-hosted, it's one SQLite file on your machine. Hosted, it's on Mindhall's servers; the [Security page](https://getmindhall.com/security/) explains how it's protected. Either way, when an AI reads your memory, what it reads becomes part of that conversation and is processed by that AI's provider, like anything else you tell it.

## Self-hosting

### Install the Hermes plugin

```bash
hermes plugins install jai-srinivas/mindhall --enable
hermes gateway restart
```

Start a new session and tell your agent about a project or a date. Then type `/mindhall` to see what it saved and who signed it.

### Connect ChatGPT, Claude and other AI apps to your own server

`mcp_server.py` serves the same memory over MCP, so ChatGPT, Claude, Claude Code and other MCP apps share it with your Hermes agents. In short:

1. Install it next to Hermes and create a secret.
2. Run it as an always-on service on `127.0.0.1:8765`.
3. Give it an HTTPS address: a free quick tunnel to try it, or your own domain to keep it.
4. Add `https://<your address>/<your secret>/mcp` as a custom connector in ChatGPT or Claude, with no authentication.

**[Step-by-step guide: Connect AI apps](https://github.com/jai-srinivas/mindhall/wiki/Connect-AI-apps)**, with every command, how to keep the address permanent, changing your secret, and troubleshooting.

Keep your address private: the secret in it is what protects your memory. Requests without it get a 404. Each app signs its own changes ("ChatGPT", "Claude") automatically, and your own edits in the dashboard are signed **You** (change it with `MINDHALL_WEB_NAME`).

The dashboard loads nothing from other sites and never sends its address on, so the secret in it stays private. Don't share screenshots of the address bar. On your own server the on/off switch goes by the name each app reports, so it's a convenience, not a lock.

### Use it with an AI app on the same computer

Claude Desktop, Claude Code, Grok Build (formerly Cursor) and other apps that run on your computer can start Mindhall themselves as a local (stdio) server: no address, no secret and no tunnel, and the same memory file as your Hermes agents. It needs Python with the MCP SDK (`mcp>=2,<3`). Replace `/path/to/mindhall` with the folder that holds `mcp_server.py`, and if your Python with the MCP SDK isn't the default `python3`, give its full path instead.

**Claude Code:**

```bash
claude mcp add --scope user --env MINDHALL_MCP_TRANSPORT=stdio mindhall -- python3 /path/to/mindhall/mcp_server.py
```

**Claude Desktop** (Settings → Developer → Edit Config) **or Grok Build** (`~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "mindhall": {
      "command": "python3",
      "args": ["/path/to/mindhall/mcp_server.py"],
      "env": { "MINDHALL_MCP_TRANSPORT": "stdio" }
    }
  }
}
```

If you set `MINDHALL_DB` for Hermes, add the same value to `env`. Local mode serves no dashboard; run the web server above when you want it.

### Settings

Set these in a profile's `.env` (`~/.hermes/.env` for the default profile, `~/.hermes/profiles/<name>/.env` for others). Mindhall reads them through Hermes's profile-aware settings, never by opening the file itself.

| Variable | What it does | Default |
| --- | --- | --- |
| `MINDHALL_AGENT_NAME` | The name this profile signs changes with | `Hermes <Profile>`, or `Hermes` for the default profile |
| `MINDHALL_DB` | Where this profile's memory is stored. If you change it, set the same value for the MCP server too | `~/.mindhall/mindhall.db`, shared by every profile |

Every profile shares one memory by default, which is the point. Give a profile its own `MINDHALL_DB` to keep it separate, for example a demo or a personal agent.

### Updating

```bash
hermes plugins update mindhall
hermes gateway restart
```

If you installed Mindhall separately into a profile (for example from the desktop app's Install from Git), that profile keeps its own copy. Update each one too:

```bash
HERMES_HOME=~/.hermes/profiles/<name> hermes plugins update mindhall
```

`/mindhall` ends with the profile and name in use, so you can check any agent at a glance.

### What Mindhall touches

- **One local SQLite file** at `~/.mindhall/mindhall.db` (or your `MINDHALL_DB`), plus `~/.mindhall/sessions.json`, which remembers which profile each session belongs to.
- **No network calls** from the Hermes plugin, no telemetry, no credentials.
- **The MCP server is optional** and listens only on localhost. It also serves the dashboard. It's reachable from outside only if you expose it yourself, for example with a tunnel.
- Text is capped at 500 characters per note, name, step or date label.
- **Read receipts** (when each AI last read your memory) are kept in the same file. Nothing leaves your machine.

### Known issues

- **Signatures follow the profile Hermes assigns to each session.** Agents on their own profile, such as a profile's Telegram bot, sign with that profile's name. In some setups, desktop-app sessions run under the default profile whichever profile is selected in the app, so they sign with the default profile's name.
- The self-hosted MCP server protects your memory with a secret address, not a login. The hosted version at [getmindhall.com](https://getmindhall.com) uses sign-in, with each AI app connected separately.

## Develop

```bash
uvx --with 'mcp>=2,<3' pytest -q
```

The tests cover the engine, settings, the plugin, the MCP server and the dashboard, and need no Hermes install. They also check that memories stay compatible with older copies of the engine (`tests/legacy`). Without the MCP SDK, the MCP server's tests are skipped.

CI also runs the suite in three time zones and on Python 3.9. [AGENTS.md](AGENTS.md) has the exact commands and the rules for working on this repo.

## Coming next

- Memory provider mode, for people who want Mindhall as their Hermes agent's main memory
- More step-by-step guides, starting with Grok Build and Codex

## Community

- Questions and ideas: [GitHub Discussions](https://github.com/jai-srinivas/mindhall/discussions)
- Chat: [Discord](https://discord.gg/WU78SjbYCC)
- News: [@getmindhall on X](https://x.com/getmindhall)
- Email: [hello@getmindhall.com](mailto:hello@getmindhall.com)
- Found a security problem? Please report it privately with "Report a vulnerability" on the Security tab, not in public.

If Mindhall is useful to you, a star helps other people find it.

## License

MIT
