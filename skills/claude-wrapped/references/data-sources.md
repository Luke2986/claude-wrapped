# Data sources

What `inventory.py` reports, where each source lives, what it contains and where it falls short.

## Where things are

| | macOS | Windows | Linux |
|---|---|---|---|
| Claude Code folder | `~/.claude` | `%USERPROFILE%\.claude` | `~/.claude` |
| Desktop app folder | `~/Library/Application Support/Claude` | `%APPDATA%\Claude` | `~/.config/Claude` |

If the environment variable `CLAUDE_CONFIG_DIR` is set, the Claude Code folder is there. The scripts handle all of this.

## The sources

**`claude_code_transcripts`** (`<claude>/projects/**/*.jsonl`). The full history of Claude Code sessions: prompts sent, tools used, commands, skills, models, files edited, hours and weekdays. The richest source, and the one with the shortest memory: Claude Code deletes old transcripts after a retention period (setting `cleanupPeriodDays`, reported by the inventory when set). A user who started in January may have detail only for the last months.

**`claude_code_stats_cache`** (`<claude>/stats-cache.json`). Daily totals (messages, sessions, tool calls, tokens per model) that survive the cleanup. It gives active days and record days for older months, but no projects, tools or commands. It may stop being updated at some point: check its date range.

**`claude_code_history`** (`<claude>/history.jsonl`). The list of prompts typed in the terminal. Used only to see which days had activity.

**`desktop_code_sessions`** (`<app>/claude-code-sessions/`). One small file per session started from the Code tab of the desktop app: title, folder, start, last activity, model, effort. Usually covers the whole year, because it is not cleaned up. This is where session titles come from, and titles are what themes are built on.

**`desktop_cowork_sessions`** (`<app>/local-agent-mode-sessions/`). The same for Cowork sessions, including scheduled tasks.

**`chat_export`**. The export of claude.ai conversations, which exists only if the user requested it. The inventory looks in Downloads and Desktop and in their subfolders, or where `--export-dir` points. It marks as `usable` a zip that contains `conversations.json`. A `manifest-*.json` is not data: it is a list of links to the zips (see the guide).

## Reading the inventory

- `uses_claude_code: false` and no usable export: there is nothing to build from yet. Go to the guide.
- `months_without_detail`: months where sessions exist (desktop metadata or history) but transcripts and stats cache do not. Totals of sessions and days are fine; tools, commands and "what I asked" are not available for those months.
- `months_with_daily_totals_only`: months covered by the stats cache but not by transcripts. Active days, messages per day and sessions exist; projects, tools and commands do not.
- `months_without_any_claude_code_trace`: no Claude Code at all in those months. Often simply true (the user started later). Ask.
- A user who works only in the terminal has no desktop sessions: titles then come from the summaries inside transcripts, which are fewer. Lean more on project folder names for themes.
- A user who works only in the desktop app Code tab still has transcripts: the app uses the same Claude Code folder.

## Limits to keep in mind

- The chat export does not say which project a chat belongs to. Projects are listed separately (names and creation dates).
- Chats deleted by the user are not in the export.
- Sessions in the terminal and sessions in the desktop app overlap. Never add the two counts (see `cards.md`).
- Data from other computers is not here. If the user works on two machines, the Wrapped covers this one unless they bring the other `.claude` folder; the scripts accept `CLAUDE_CONFIG_DIR=<path>` to read a copy.
- File formats change between versions. If a field is missing the scripts skip it; if a whole section comes back empty while the inventory says the source exists, look at the keys of one file and adapt.
