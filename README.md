# things-planner

Weekly auto-planner for [Things 3](https://culturedcode.com/things/) that distributes open to-dos across the work week and renders them into an interactive, hand-drawn pencil-style HTML dashboard.

## How it works

1. `run.sh` launches [Claude Code](https://claude.com/claude-code) with the [Things 3 MCP server](https://github.com/hald/things-mcp), instructed by `plan_prompt.md` to:
   - pull all open to-dos from Inbox / Today / Anytime / Upcoming,
   - spread them across Monday–Friday of the current week (deadlines and the "Important" tag go early in the week, load balanced, related tasks grouped),
   - write the result to `plan.json`,
   - optionally push the assigned dates back into Things via `update_todo` (skipped in dry-run).
2. `render_dashboard.py` turns `plan.json` into `weekly_plan.html` — a single self-contained file (inline CSS/SVG/JS, no build step) styled as a warm pencil sketchbook: drag & drop between days, checkboxes, per-task notes, day/night theme, print/PDF, per-day progress rings and confetti on completion, state kept in `localStorage`.
3. `com.sasha.things-planner.plist` is a macOS `launchd` job that runs the whole thing every Monday at 09:00.

`plan.json` and `weekly_plan.html` are generated locally each run and gitignored — they contain real to-do content, not the tool itself.

## Stack

- Bash (`run.sh`) orchestrating a headless Claude Code call (`--mcp-config`, `--allowedTools`, `--permission-mode acceptEdits`)
- [things-mcp](https://github.com/hald/things-mcp) (via `uvx`) for read/write access to the local Things 3 database
- Python 3, standard library only, for the dashboard renderer
- macOS `launchd` for weekly scheduling

## Run it

Requirements: Things 3 on macOS, [Claude Code CLI](https://claude.com/claude-code) authenticated (keychain or `CLAUDE_CODE_OAUTH_TOKEN`), `uvx` installed, `things-mcp` reachable via `uvx things-mcp`.

```bash
bash run.sh              # live: writes dates back into Things + renders the dashboard
DRY_RUN=1 bash run.sh    # preview only, no writes to Things
```

Both modes write `plan.json` and open `weekly_plan.html` in the browser.

To automate it weekly, copy `com.sasha.things-planner.plist` into `~/Library/LaunchAgents/` (replace `YOUR_USER` with your macOS username and point it at your clone), then:

```bash
launchctl load ~/Library/LaunchAgents/com.sasha.things-planner.plist
```

`claude_design_prompt.md` is a standalone design brief for the "warm pencil sketchbook" visual identity used by the dashboard — reusable as a system prompt for other interfaces in the same style.

## Author

[Aleksandr Shulgin](https://github.com/Sanexxxx777) (@Aleksandr_NFA)
