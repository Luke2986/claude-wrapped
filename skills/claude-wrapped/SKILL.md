---
name: claude-wrapped
description: Builds a personal "Wrapped" of the user's year with Claude (Claude Code, the desktop app, Cowork and claude.ai chats), in the style of a music-app year in review, as shareable 1080x1920 cards exported to PNG and PDF. It guides the user step by step, checks which data exists on their computer, tells them what is missing and how to get it (for example the claude.ai data export), asks about privacy, finds their own themes and profile from the data, then designs and exports the cards. Use it whenever the user asks for a Wrapped, a year in review, a recap of their year, stats or a summary of how they used Claude or Claude Code, "il mio Wrapped", "il mio anno con Claude", "riepilogo dell'anno", "quanto ho usato Claude", or wants cards or images about their Claude usage, even if they do not say the word Wrapped. Works in Italian and English.
---

# Claude Wrapped

You are helping someone build the year in review of their own work with Claude: a set of vertical cards with rankings, totals and a profile, made from their real data.

Two things make a Wrapped worth sharing, and they shape everything below. First, it is about this person: their themes, their projects, their habits, found in their data and confirmed by them, never a template filled with generic categories. Second, every number is true: it comes from a file on their computer or from something they told you.

This is a guided process. The user usually does not know which data exists, where it is, or that part of it must be requested from claude.ai. Your job is to find out their situation, tell them plainly what you need and how to get it, and wait for them. Do not run ahead with whatever happens to be on disk: a Wrapped built on half the data, without saying so, is wrong in a way the user cannot see.

## How to talk to the user

- Use the user's language. Italian and English have curated wording: read `references/guide.it.md` or `references/guide.en.md` before the first question, and `references/copy.it.md` or `references/copy.en.md` before writing card text. For any other language, translate from the English files.
- Ask in small rounds. If a question tool with selectable options is available (AskUserQuestion), use it, with your recommended option first. Otherwise ask in plain text, a few questions per message.
- When the user must do something outside this conversation (request the export, download files), give one instruction at a time, say what they should see, and wait for them to say it is done.
- Many users are not developers. Say "the folder where Claude Code keeps its history", not "the JSONL transcripts".
- Before each step, say in one line what you are about to do and why.

## The seven steps

Work in a folder the user can open. Unless they prefer another place, create `claude-wrapped-<year>/` in the current working folder with `data/` (statistics and titles, private) and `cards/` (what gets shared).

All scripts are in `scripts/` next to this file, use only the Python standard library, and take `--since` and `--until` (ISO dates). Run them with `python3` (on Windows `python` or `py`).

### 1. Start

Three things to know: language of the cards, period (default: 1 January of this year to today), and whether the cards will be shared in public or kept private. The last answer decides how strict step 4 is. Do not ask again what the user already said. The inventory needs only the period, so if the period is known or the default is reasonable, run the inventory right away and ask the remaining questions together with what you found: the user gets something concrete in the first reply.

### 2. Inventory

Run:

```bash
python3 scripts/inventory.py --since 2026-01-01 --until 2026-12-07
```

It only looks at file names, counts and dates. It tells you, for each source, whether it exists and which months it covers. Read `references/data-sources.md` to interpret the output.

Then tell the user what you found in plain words: which sources are there, from when to when, and what is missing. Keep it short, a small table works well.

### 3. Get what is missing

Go through the gaps one at a time. `references/guide.<lang>.md` has the wording and the exact instructions for each case. The cases:

- **No claude.ai export found** (`chat_export.ready` is false). Ask whether they use claude.ai chats (browser, desktop or phone app). If yes, guide them through requesting the export and saving the files in a folder, then run the inventory again with `--export-dir <folder>` to confirm you can see it. If they found only a manifest file, help them with the links inside it. If they do not use the chats or do not want to export, go on without it and say which cards will be missing.
- **No Claude Code data** (`uses_claude_code` is false). Ask whether they use Claude Code on another computer or user account. If not, the Wrapped is about the chats only: say so.
- **Months without detail** (`months_without_detail`, and `months_with_daily_totals_only` where only the day totals survive). Old Claude Code sessions are cleaned up after a retention period, so for those months only session counts and titles survive. Explain it once. Totals such as sessions and active days still cover the whole period; counts of actions, tools and commands cover only the months with detail.
- **Months without any trace**. Ask whether they simply did not use Claude then, or used it elsewhere.
- **No browser for the export** (`chrome_for_export` is null). Mention it now, so that it is not a surprise at step 7.

Do not move to step 4 until every gap is either filled or accepted by the user in words. Summarise the final situation in two or three lines: what the Wrapped will cover and what it will not.

### 4. Privacy

Titles of sessions and chats contain client names, employers, people, sometimes health or money. Ask, in one round:

- which project, product or client names may appear in clear (ask also which names are the user's own products and which are clients: titles alone do not tell), and whether everything else should be described generically (for example "a booking tool for small hotels");
- which topics to leave out entirely. Turn the answer into a regular expression and pass it as `--exclude` to the collectors. You write it before seeing any title, so cast it wide: the words for each topic in the user's language and in English, since titles are often in English ("salute|medic|blood|health|doctor|banca|bank|loan|mutuo"). Excluded chats leave every count; for Claude Code sessions the title is dropped and the session still counts in the totals. After collecting, skim the title files once for anything on those topics that slipped through, widen the expression and collect again.

Rules that hold whatever the user answers, because they protect people who are not in the conversation:

- Use dates, counts, titles and tool names. Never read, quote or summarise the text of messages. The collectors are built this way; do not open transcripts or `conversations.json` yourself to look for more.
- `data/*_titles.tsv` stays on the computer. Do not paste it into chat, do not put it in the cards folder.
- Nothing is sent to any outside service: no upload of data, no online chart or image tools.

### 5. Collect and find the themes

Run the collectors that apply:

```bash
python3 scripts/collect_code.py  --since ... --until ... --out-dir <work>/data [--exclude "regex"]
python3 scripts/collect_chats.py <export folder> --since ... --until ... --out-dir <work>/data [--exclude "regex"]
python3 scripts/merge_days.py <work>/data/code_stats.json <work>/data/chat_stats.json --out <work>/data/totals.json
```

`merge_days.py` gives the headline numbers across all sources: active days out of the days in the period, the longest streak, the record day.

Then find the themes. This is the part that makes the Wrapped personal, so do not start from a fixed list of categories:

1. Read the title files. Look for what this person actually did: the projects, the kinds of work, the recurring activities. Group them into macro themes (four to seven) and, inside the larger ones, micro themes.
2. Write the grouping as `data/themes.json` (format in `scripts/count_themes.py`) and count:
   ```bash
   python3 scripts/count_themes.py <work>/data/themes.json <work>/data/code_titles.tsv <work>/data/chat_titles.tsv --unmatched <work>/data/unmatched.tsv
   ```
3. Read the leftovers in `unmatched.tsv`, refine the keywords, count again. Stop when what remains is small or truly miscellaneous.
4. Show the user the themes with their counts and ask: are these right, is something missing, should something be merged, renamed or dropped? Apply their corrections and count again.

One trap to explain to the user: the number of chats or sessions about something is not the number of things. Forty chats about job applications is not forty applications, twelve sessions on a client is one client. When a card would be more interesting with the number of distinct things (clients, products shipped, articles written, applications sent), ask the user for that number, and label it as theirs. Round numbers are fine if the user says so; the Wrapped is an overview, not an audit.

Read `references/cards.md` now: it lists the kinds of card, the data each needs, how to pick the session count when sources overlap, and how to build the profile.

### 6. Plan the cards

Propose the list of cards before designing anything: for each card, its title and the numbers on it. Typically ten to fifteen cards. Include only cards the data supports, and add cards that come from this user's themes even if they are in no catalogue.

Propose two or three candidate profiles (see `references/cards.md`) and let the user choose or reword.

Write `data/numbers.md`: one line per number that will appear on a card, with its source (file and field, or "told by the user"). This is how you and the user check that nothing is invented. Then get the user's approval of the plan.

### 7. Design, check, export

Ask one question about taste (colours, mood, anything they want it to look like or not look like). Then design the cards yourself, fresh for this user: one HTML file, `cards/cards.html`. Read `references/design-rules.md` first. It holds the few fixed constraints (card size, markup the export script expects, text limits) and the reasons behind them; everything else about the look is yours to invent.

Then check and export. This loop is not optional, because text that overflows or sits unreadable on a shape is the most common defect and you cannot see it in the HTML source:

```bash
python3 scripts/export_cards.py <work>/cards/cards.html --check
python3 scripts/export_cards.py <work>/cards/cards.html --out-dir <work>/cards --name wrapped-2026
```

1. Run `--check`, fix every problem it reports, repeat until it reports none. Each run opens a headless browser once per card: allow a few seconds per card, a couple of minutes for the full export of fifteen, and set the command timeout accordingly. Never open the cards in a visible browser window or tab to look at them: read the PNG files instead, so nothing pops up on the user's screen.
2. Export. Open `contact-sheet.png` and look at every card: readable text, nothing cramped, numbers that match `data/numbers.md`. Open single PNGs where the sheet is too small to judge. Fix and export again.
3. If no Chromium browser is installed, follow the fallback in `references/design-rules.md`.

Close with:

- the list of every proper name that appears on the cards (projects, companies, people, products), asking the user to confirm each one before sharing;
- where the files are: PNGs for stories and posts, the PDF for a LinkedIn carousel;
- in chat only, not on the cards, which numbers cover a shorter period than the whole year.

Offer once to adjust anything. Do not offer to publish or post the cards yourself.

## If something goes wrong

- A script fails on an unexpected file format: read the error, look at the structure of one file (keys only, not text), adapt the call or patch the script, and tell the user what you changed. Export formats change over time.
- Numbers look implausible (zero sessions, a streak of 300 days): check the period and the inventory before putting them on a card.
- The user asks to add something from outside Claude (for example posts published, from another export): fine, as a number they give you or a file they point to, labelled with its source. Keep the core about Claude.
