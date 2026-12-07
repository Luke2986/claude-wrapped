# Guide wording, English

Curated wording for the questions and instructions. Adapt names and numbers to the situation; keep the tone: plain, short, one thing at a time.

## Step 1, start

> I'll build your Wrapped in seven steps: I check which data you have, tell you what's missing and how to get it, ask a few privacy questions, find your themes, plan the cards with you, then design and export them. Three quick questions first.

1. Language of the cards: English, Italian, other.
2. Period: from 1 January to today, or other dates.
3. Will you share the cards (LinkedIn, social) or keep them for yourself? If shared, I'll be stricter about names.

## Step 2, what I found

> Here is what I found on this computer for [period]:
>
> | Source | Found | Covers |
> |---|---|---|
> | Claude Code sessions (detail) | yes | Jun - Dec |
> | Claude Code sessions (titles) | yes | Jan - Dec |
> | Cowork | yes | Sep - Dec |
> | claude.ai chats | not yet | needs an export |

Then one sentence per gap, and say you will go through them one at a time.

## Step 3, the claude.ai export

Ask first:

> Do you also use Claude in chat (claude.ai in the browser, the desktop app or the phone app)? Those conversations are not on this computer: you have to request them from Anthropic. It takes a few minutes of your time, then a wait for an email.

If yes, guide one instruction at a time:

1. > Open claude.ai (or the desktop app), click your name or initials at the bottom left, then **Settings**.
2. > Go to **Privacy** and click **Export data**. Confirm. Tell me when it's done.
3. > Anthropic sends you an email with a download link. It can take from a few minutes to a few hours, and the link expires after about a day. Tell me when the email arrives.
4. > Download what the link gives you and put everything in one folder, for example `claude-export` inside Downloads. Don't unzip anything. Tell me the folder.

Menu names move between versions. If the user does not find an item, ask what they see on screen instead of insisting.

What the user may get:

- **One zip.** It contains `conversations.json`. Done.
- **Several zips** (conversations, projects, memories and others). Only `conversations` and `projects` matter here. All in the same folder is fine.
- **A file called `manifest-….json` instead of a zip.** It is a list of download links, one per zip. Open it, show the user the links for the conversations and projects files, and ask them to click each and save it in the folder. Do not download the files yourself: the links are personal and tied to their account.

Then run the inventory again with `--export-dir` and confirm: "I can see your export: N chats."

If the user prefers not to export:

> No problem. The Wrapped will cover Claude Code and Cowork only. The cards about your chats (how many, when, what about) will be missing.

## Step 3, other gaps

Months without detail:

> For [months] I have the list of your sessions with titles, but not the detail of what happened inside: Claude Code deletes old history after a while. So totals like sessions and active days cover the whole year, while counts of tools and commands start from [month]. I'll keep that in mind when choosing the numbers.

No Claude Code data:

> I can't find Claude Code history on this computer. Do you use it on another computer or account? If not, the Wrapped will be about your chats.

No browser for the export:

> To turn the cards into images I use Chrome or another Chromium browser, and I can't find one here. You can install one now, or at the end I'll give you an HTML file to print to PDF from your browser.

Tip for next year, only if the user asks why history is missing: the retention can be raised in Claude Code settings (`cleanupPeriodDays`). Mention it, do not change it yourself.

## Step 4, privacy

> Session and chat titles often contain names: clients, employers, people. Two questions.

1. Which names can appear on the cards as they are? (your own product, an open source project). Everything else I'll describe generically, for example "a booking tool for small hotels".
2. Are there topics I should leave out completely? Typical ones: health, money and banking, family, job search.

> I work on dates, counts and titles only. I don't read the text of your conversations, and nothing leaves this computer.

## Step 5, themes

> From your titles, these are the themes I see. The number is how many sessions and chats touch each one; one session can count in more than one.
>
> 1. [Theme], 214: [micro], [micro]
> 2. …
>
> Is this how you'd describe your year? Tell me what to merge, rename, drop or add.

On distinct things:

> [N] chats about [topic] doesn't mean [N] [things]. How many [clients / applications / articles] were there really? A round number is fine.

## Step 6, plan

> Here is the plan: [N] cards. For each one, the title and the numbers on it. Tell me what to cut, add or change before I design.

Profile:

> For your profile I see three options, each backed by your numbers: …

## Step 7, design and close

> One question on the look: colours or mood you'd like, or something you don't want?

Closing:

> Done: [N] cards. PNGs are in [folder], the PDF for a LinkedIn carousel is [file].
> Names that appear on the cards: […]. Confirm each one before you share.
> Not on the cards, for your information: [numbers that cover a shorter period].
