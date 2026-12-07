#!/usr/bin/env python3
"""Build fake home folders to try the skill without touching real data.

  python3 make_fixtures.py <out-dir>

Creates three homes for an invented freelance developer:
  home-full       Claude Code (detail from July, titles all year), Cowork, chat export in Downloads
  home-code-only  Claude Code only, no chat export
  home-chat-only  chat export only, no Claude Code
Run the skill scripts against one of them with HOME=<out-dir>/home-full (on Windows set USERPROFILE and APPDATA).
Everything in here is made up.
"""
import datetime
import json
import os
import platform
import random
import sys
import uuid
import zipfile

R = random.Random(7)
START, END = datetime.date(2026, 1, 8), datetime.date(2026, 12, 7)
PROJECTS = [("tidepool", 0.55), ("harbor-dental-booking", 0.2), ("recipe-box", 0.12), ("invoice-scripts", 0.08), ("rust-katas", 0.05)]
TITLES = {
    "tidepool": ["Fix tide chart timezone bug", "Add push alerts for swell size", "Refactor forecast cache", "Review PR on spot search",
                 "Onboarding screen redesign", "Stripe subscription webhook", "Write tests for wind parser", "Fix crash on offline map",
                 "Release notes for version 2.3", "Audit accessibility of the forecast page"],
    "harbor-dental-booking": ["Calendar sync with Google for Harbor Dental", "Fix double booking bug", "SMS reminder feature",
                              "Review data model for patients", "Deploy staging for Harbor Dental"],
    "recipe-box": ["Import recipes from photos", "Shopping list feature", "Fix unit conversion bug"],
    "invoice-scripts": ["Quarterly VAT summary script", "Invoice PDF template", "Late payment reminder emails"],
    "rust-katas": ["Rust ownership exercises", "Rewrite parser kata in Rust"],
}
CHAT_TITLES = ["Pricing a fixed-fee project", "Email to client about scope change", "Rust lifetimes explained", "Blog post draft: tide tables",
               "Newsletter for Tidepool users", "Contract clause on late payment", "Plan a surf trip to Portugal", "Blood test results question",
               "Bank loan comparison", "Landing page copy for Tidepool", "How to say no to a client", "Proposal for Harbor Dental phase two",
               "Talk outline for local meetup", "Explain webhooks to a non-technical client", "Blog post draft: reading swell period",
               "Rate increase letter", "Rust error handling patterns", "App Store description rewrite", "Weekly review template",
               "Podcast pitch about indie apps"]
SLASH = ["review", "test", "commit", "plan", "release-notes"]
TOOLS = [("Bash", {"command": "npm test"}), ("Bash", {"command": "git status"}), ("Read", {"file_path": "/x/src/app.ts"}),
         ("Edit", {"file_path": "/x/src/forecast.ts"}), ("Edit", {"file_path": "/x/README.md"}), ("Write", {"file_path": "/x/docs/notes.md"}),
         ("Grep", {"pattern": "tide"}), ("mcp__browser__click", {}), ("Skill", {"skill": "code-review"}), ("WebSearch", {"query": "x"})]
MODELS = ["claude-sonnet-4-5-20250929", "claude-opus-4-6", "claude-opus-4-7[1m]", "claude-sonnet-5", "claude-haiku-5-5"]
PROMPTS = ["thanks, now run the tests", "no, keep the old name", "please add a test for this", "perfect", "it doesn't work on mobile",
           "fix the failing test", "make the button bigger", "explain this function", "no, revert that", "ship it"]


def app_dir(home):
    s = platform.system()
    if s == "Darwin":
        return os.path.join(home, "Library", "Application Support", "Claude")
    if s == "Windows":
        return os.path.join(home, "AppData", "Roaming", "Claude")
    return os.path.join(home, ".config", "Claude")


def pick_project():
    x, acc = R.random(), 0
    for p, w in PROJECTS:
        acc += w
        if x <= acc:
            return p
    return PROJECTS[0][0]


def work_days():
    """Skewed to weekends and evenings, with one long streak in spring."""
    days, d = [], START
    while d <= END:
        streak = datetime.date(2026, 3, 2) <= d <= datetime.date(2026, 4, 12)
        p = 0.85 if d.weekday() >= 5 else 0.45
        if streak or R.random() < p:
            days.append(d)
        d += datetime.timedelta(days=1)
    return days


def iso(d, hour, minute):
    return datetime.datetime(d.year, d.month, d.day, hour, minute, tzinfo=datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def claude_code(home, days, detail_from):
    cdir, adir = os.path.join(home, ".claude"), app_dir(home)
    cache = []
    for d in days:
        n_sessions = R.choice([1, 1, 2, 2, 3, 4]) + (2 if d.weekday() >= 5 else 0)
        day_msgs = 0
        for _ in range(n_sessions):
            proj, sid = pick_project(), str(uuid.UUID(int=R.getrandbits(128)))
            hour = R.choice([7, 8, 20, 21, 21, 22, 22, 23, 14, 16])
            cwd = "/Users/maya/code/" + proj
            folder = os.path.join(adir, "claude-code-sessions", "acct", "org")
            os.makedirs(folder, exist_ok=True)
            json.dump({"sessionId": sid, "title": R.choice(TITLES[proj]), "cwd": cwd, "originCwd": cwd,
                       "createdAt": int(datetime.datetime(d.year, d.month, d.day, hour, 5, tzinfo=datetime.timezone.utc).timestamp() * 1000),
                       "lastActivityAt": int(datetime.datetime(d.year, d.month, d.day, hour, 50, tzinfo=datetime.timezone.utc).timestamp() * 1000),
                       "model": R.choice(MODELS), "effort": R.choice(["high", "high", "max", "medium"])},
                      open(os.path.join(folder, "local_%s.json" % sid), "w"))
            turns = R.randint(3, 14)
            day_msgs += turns * 2
            if d < detail_from:
                continue
            pdir = os.path.join(cdir, "projects", cwd.replace("/", "-"))
            os.makedirs(pdir, exist_ok=True)
            with open(os.path.join(pdir, sid + ".jsonl"), "w") as fh:
                for t in range(turns):
                    text = R.choice(PROMPTS)
                    if R.random() < 0.25:
                        text = "<command-name>/%s</command-name>" % R.choice(SLASH)
                    fh.write(json.dumps({"type": "user", "uuid": str(uuid.UUID(int=R.getrandbits(128))), "sessionId": sid, "cwd": cwd,
                                         "timestamp": iso(d, hour, 5 + t * 3), "message": {"role": "user", "content": text}}) + "\n")
                    content = [{"type": "text", "text": "ok"}]
                    for _ in range(R.randint(1, 6)):
                        n, inp = R.choice(TOOLS)
                        content.append({"type": "tool_use", "name": n, "input": inp})
                    fh.write(json.dumps({"type": "assistant", "uuid": str(uuid.UUID(int=R.getrandbits(128))), "sessionId": sid, "cwd": cwd,
                                         "timestamp": iso(d, hour, 6 + t * 3),
                                         "message": {"id": "msg_%x" % R.getrandbits(48), "role": "assistant", "model": R.choice(MODELS),
                                                     "usage": {"input_tokens": 900, "output_tokens": 400}, "content": content}}) + "\n")
        if d < detail_from and d < datetime.date(2026, 4, 1):
            cache.append({"date": d.isoformat(), "messageCount": day_msgs * 6, "sessionCount": n_sessions, "toolCallCount": day_msgs * 3})
    os.makedirs(cdir, exist_ok=True)
    json.dump({"dailyActivity": cache, "dailyModelTokens": [{"date": c["date"], "tokensByModel": {"claude-opus-4-5-20251101": 50000}} for c in cache]},
              open(os.path.join(cdir, "stats-cache.json"), "w"))
    cw = os.path.join(adir, "local-agent-mode-sessions", "acct", "org")
    os.makedirs(cw, exist_ok=True)
    for i, d in enumerate([x for x in days if x >= datetime.date(2026, 9, 1)][:30]):
        json.dump({"title": "Morning brief" if i % 3 else "Tidy the invoices folder", "cwd": "/Users/maya/Documents",
                   "createdAt": int(datetime.datetime(d.year, d.month, d.day, 7, 0, tzinfo=datetime.timezone.utc).timestamp() * 1000),
                   "lastActivityAt": int(datetime.datetime(d.year, d.month, d.day, 7, 9, tzinfo=datetime.timezone.utc).timestamp() * 1000),
                   "model": "claude-sonnet-5", "scheduledTaskId": "brief" if i % 3 else None},
                  open(os.path.join(cw, "local_cw%03d.json" % i), "w"))


def chat_export(home, days):
    convs = []
    for d in days:
        if R.random() > 0.5:
            continue
        for _ in range(R.choice([1, 1, 2])):
            hour, msgs = R.choice([9, 12, 13, 18, 19, 19, 20]), []
            for t in range(R.randint(1, 8)):
                msgs.append({"sender": "human", "created_at": iso(d, hour, t * 4), "text": "question text is not used",
                             "attachments": [{}] if R.random() < 0.15 else [], "files": [], "content": []})
                msgs.append({"sender": "assistant", "created_at": iso(d, hour, t * 4 + 1), "text": "answer",
                             "content": [{"type": "tool_use", "name": "web_search"}] if R.random() < 0.3 else []})
            convs.append({"uuid": str(uuid.UUID(int=R.getrandbits(128))), "name": R.choice(CHAT_TITLES),
                          "created_at": iso(d, hour, 0), "updated_at": iso(d, hour, 40), "chat_messages": msgs})
    out = os.path.join(home, "Downloads", "claude-export")
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(os.path.join(out, "conversations-000.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("conversations.json", json.dumps(convs))
    with zipfile.ZipFile(os.path.join(out, "projects-000.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for i, n in enumerate(["Tidepool marketing", "Client proposals", "Learning Rust"]):
            z.writestr("projects/p%d.json" % i, json.dumps({"uuid": "p%d" % i, "name": n, "created_at": "2026-02-0%dT10:00:00Z" % (i + 1), "docs": []}))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "fixtures"
    days = work_days()
    full = os.path.join(out, "home-full")
    claude_code(full, days, datetime.date(2026, 7, 1))
    chat_export(full, days)
    code = os.path.join(out, "home-code-only")
    claude_code(code, days, datetime.date(2026, 7, 1))
    os.makedirs(os.path.join(code, "Downloads"), exist_ok=True)
    chat = os.path.join(out, "home-chat-only")
    chat_export(chat, days)
    print("fixtures written to", os.path.abspath(out), "-", len(days), "work days")


if __name__ == "__main__":
    main()
