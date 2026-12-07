#!/usr/bin/env python3
"""Step 5 of the Wrapped: aggregate the claude.ai chat export.

Give it the folder (or the files) where the export zips were saved. It reads conversations.json
straight from the zip, so nothing is unpacked on disk. Writes two files in --out-dir:
  chat_stats.json   counts only
  chat_titles.tsv   chat titles (keep local, may hold private names)
Message text is never written. Only message dates, senders, lengths and tool names are used.
"""
import argparse
import collections
import glob
import json
import os
import re
import zipfile

import common

C = collections.Counter


def load(paths):
    convs, projects = [], []
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(glob.glob(os.path.join(p, "*.zip"))) + sorted(glob.glob(os.path.join(p, "conversations*.json")))
            files += sorted(glob.glob(os.path.join(p, "projects", "*.json")))
        else:
            files.append(p)
    for f in files:
        if f.lower().endswith(".zip"):
            try:
                z = zipfile.ZipFile(f)
            except (zipfile.BadZipFile, OSError):
                continue
            for n in z.namelist():
                base = os.path.basename(n)
                try:
                    if base == "conversations.json":
                        convs += json.loads(z.read(n).decode("utf-8", "replace"))
                    elif base == "projects.json":
                        projects += json.loads(z.read(n).decode("utf-8", "replace"))
                    elif n.replace("\\", "/").split("/")[-2:-1] == ["projects"] and base.endswith(".json"):
                        projects.append(json.loads(z.read(n).decode("utf-8", "replace")))
                except (ValueError, KeyError):
                    continue
        elif os.path.basename(f).startswith("conversations"):
            convs += json.load(open(f, encoding="utf-8", errors="replace"))
        elif f.endswith(".json") and os.path.basename(os.path.dirname(f)) == "projects":
            projects.append(json.load(open(f, encoding="utf-8", errors="replace")))
    seen, out = set(), []
    for c in convs:
        if isinstance(c, dict) and c.get("uuid") not in seen:
            seen.add(c.get("uuid"))
            out.append(c)
    return out, [p for p in projects if isinstance(p, dict)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help="export folder, zip files or conversations.json")
    ap.add_argument("--since", default=common.default_since())
    ap.add_argument("--until", default=common.default_until())
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--exclude", default="", help="regex on chat titles; matching chats are left out of every count and never written")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    excl = re.compile(a.exclude, re.I) if a.exclude else None
    convs, projects = load(a.paths)
    if not convs:
        print(json.dumps({"error": "no conversations.json found in " + ", ".join(a.paths)}))
        raise SystemExit(1)

    days, hours, wd, month, tools = C(), C(), C(), C(), C()
    human = assistant = words = attachments = files = 0
    sizes, titles, untitled, skipped = [], [], 0, 0
    for c in convs:
        n = 0
        first = None
        t = (c.get("name") or "").strip()
        if excl and t and excl.search(t):
            if any((common.to_local(m.get("created_at")) or 0) and a.since <= common.to_local(m.get("created_at")).date().isoformat() <= a.until
                   for m in c.get("chat_messages") or []):
                skipped += 1
            continue
        for m in c.get("chat_messages") or []:
            dt = common.to_local(m.get("created_at"))
            if not dt or not (a.since <= dt.date().isoformat() <= a.until):
                continue
            n += 1
            first = first or dt
            if m.get("sender") == "human":
                human += 1
                d = dt.date().isoformat()
                days[d] += 1
                month[d[:7]] += 1
                hours[dt.hour] += 1
                wd[dt.weekday()] += 1
                words += len((m.get("text") or "").split())
                attachments += len(m.get("attachments") or [])
                files += len(m.get("files") or [])
            else:
                assistant += 1
            for b in m.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tools[str(b.get("name"))] += 1
        if not n:
            continue
        sizes.append(n)
        if not t:
            untitled += 1
        else:
            titles.append((first.date().isoformat(), n, re.sub(r"\s+", " ", t)))

    ds = sorted(days)
    st = common.streak(ds)
    sizes.sort()
    tot = sum(wd.values())
    proj_in_period = [p for p in projects if (p.get("created_at") or "")[:10] >= a.since]
    res = {
        "period": [a.since, a.until],
        "note": "Counts only. weekday 0 = Monday. The export does not say which project a chat belongs to.",
        "chats": len(sizes), "messages_from_user": human, "messages_from_claude": assistant, "words_from_user": words,
        "attachments": attachments, "files": files,
        "active_days": ds, "active_days_count": len(ds), "range": [ds[0], ds[-1]] if ds else None,
        "streak": {"days": st[0], "start": st[1], "end": st[2]},
        "by_month_messages": sorted(month.items()), "by_hour": sorted(hours.items()), "by_weekday": sorted(wd.items()),
        "weekend_share": round((wd[5] + wd[6]) / tot, 3) if tot else None,
        "record_days_by_messages": sorted(((n, d) for d, n in days.items()), reverse=True)[:5],
        "day_messages": dict(days),
        "longest_chats_messages": sizes[-5:], "median_chat_messages": sizes[len(sizes) // 2] if sizes else 0,
        "chats_with_one_exchange": sum(s <= 2 for s in sizes),
        "tools": tools.most_common(30),
        "projects_total": len(projects), "projects_created_in_period": len(proj_in_period),
        "untitled_chats": untitled, "chats_left_out_by_exclude": skipped,
    }
    json.dump(res, open(os.path.join(a.out_dir, "chat_stats.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(a.out_dir, "chat_titles.tsv"), "w") as fh:
        fh.write("source\tday\tmessages\ttitle\n")
        for d, n, t in sorted(titles):
            fh.write("chat\t%s\t%d\t%s\n" % (d, n, t))
    print(json.dumps({"written": [os.path.join(a.out_dir, "chat_stats.json"), os.path.join(a.out_dir, "chat_titles.tsv")],
                      "chats": len(sizes), "messages_from_user": human, "active_days": len(ds), "titles": len(titles),
                      "chats_left_out_by_exclude": skipped}))


if __name__ == "__main__":
    main()
