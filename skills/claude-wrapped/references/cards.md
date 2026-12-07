# Cards

Which cards can exist, what each needs, and how to choose numbers and profile. Field names refer to `code_stats.json`, `chat_stats.json` and the output of `merge_days.py`.

The Wrapped format works because it is rankings and totals, not a timeline. Keep that shape: big number, short ranking, one surprising fact. Leave the chronology out.

## Kinds of card

Use this as a menu of shapes, not a fixed sequence. Skip what the data does not support and add cards that come from the user's own themes.

| Card | Shows | Needs |
|---|---|---|
| Opening | title and period | always |
| Volume | active days out of days in the period, sessions, chats, streak | `merge_days` |
| Themes | top 5 macro themes with counts | `count_themes`, confirmed by the user |
| A theme in depth | one macro theme with its micro themes, or the user's number of distinct things | themes, user's numbers |
| Number one project | share of sessions on the top project | `desktop_code.by_project` or `transcripts.projects` |
| Top projects | top 5 by sessions | same |
| The chats | chats, messages written, active days, searches, files | `chat_stats` |
| On repeat | most used commands and skills | `transcripts.slash_commands`, `skills` |
| Tools | actions by kind: terminal, files read, edits, browser | `transcripts.tools` |
| Line-up | models used over the year | `all_models_seen`, `by_model` |
| When I work | weekday chart, weekend share, peak hour | `by_weekday`, `by_hour`, `weekend_share` |
| Record day | the day with most messages, the streak | `record_days_by_messages`, `streak` |
| Profile | a name for how this person works, with three numbers | see below |
| Curiosities | one or two odd facts | see below |
| Recap | six numbers | the best of the above |

## Choosing honest numbers

**Sessions.** Terminal sessions and desktop app sessions overlap, so never add them. Use `desktop_code.sessions` when present and larger than `transcripts.sessions` (the desktop list covers the whole year); otherwise `transcripts.sessions`; add `stats_cache.sessions` only for months that transcripts do not cover. Say "sessions in Claude Code".

**Active days and streak.** Always from `merge_days.py`, which joins every source.

**Counts with partial coverage.** Tools, commands, prompts and tokens exist only for months with transcripts. They are still true as "at least" figures. Use them, round them down ("65 thousand"), and keep the caveat for the chat with the user rather than the card. If coverage is under a third of the period, prefer shares and rankings (which hold up) over totals.

**Projects.** Names in the stats are folder names. Apply the user's privacy choices: approved names in clear, the rest described by what they are. Merge folders that are clearly the same project (copies, worktrees, renamed folders) and say so to the user.

**Models.** Merge variants of the same model and write names the way people say them ("Opus 4.6", not the identifier).

**Tools.** Translate tool names into what they do: `Bash` is "terminal commands", `Read` is "files read", `Edit` and `Write` are "edits" and "files created", browser tools are "actions in the browser", `mcp:<server>` is the name of the connected service.

**Distinct things.** Counts of chats and sessions measure attention, not output. Where the user gave the number of distinct things, lead with that and put the chat count as a small second line.

Every number on a card goes in `data/numbers.md` with its source. If you cannot write the source, the number does not go on the card.

## The profile

The profile is the card people share, so it has to be recognisably about this person. There is no list of profiles to pick from. Build it:

1. Find the two or three signals where this user is far from an ordinary pattern. Places to look: `weekend_share` (above 0.35 is unusual), peak hours (late night, early morning), streak length, one project taking most sessions, a method that dominates the commands, many models tried, chats far outweighing code or the opposite, more text files edited than code files, scheduled tasks, many short sessions or few very long ones.
2. Name the combination in two to four words, in the user's language, the way a friend would tease them. Concrete beats clever.
3. Back it with three numbers from the data.
4. Offer two or three candidates built on different signals and let the user choose or reword.

Examples of the form, to show the idea and not to reuse: "Weekend methodist" (58% of messages on Saturday and Sunday, the same three commands in 180 sessions), "Night-shift builder" (peak hour 23, 61 days in a row), "One-project person" (81% of sessions on one product).

## Curiosities

Small true facts that make people smile. Sources: `counted_words` (how often they wrote "thanks" against "no,"), `edited_file_extensions` (text against code), `interrupts` (times they stopped Claude mid-answer), `longest_sessions_hours`, `chats_with_one_exchange`, the most used terminal command, scheduled tasks that ran while they slept. Choose one or two that fit the profile. Skip any that could embarrass the user in public unless they pick it themselves.
