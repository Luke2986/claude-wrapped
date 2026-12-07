#!/usr/bin/env python3
"""Step 2 of the Wrapped: say which Claude data exists on this computer.

Looks at file names, counts and dates only. It never reads message text.
Prints one JSON object.
"""
import argparse
import collections
import glob
import json
import os
import platform
import zipfile

import common


def first_timestamp(path, max_lines=200):
    try:
        with open(path, errors="replace") as fh:
            for i, line in enumerate(fh):
                if i >= max_lines:
                    break
                try:
                    ts = json.loads(line).get("timestamp")
                except (ValueError, AttributeError):
                    continue
                dt = common.to_local(ts) if ts else None
                if dt:
                    return dt
    except OSError:
        pass
    return None


def months_between(a, b):
    y, m = int(a[:4]), int(a[5:7])
    out = []
    while "%04d-%02d" % (y, m) <= b[:7]:
        out.append("%04d-%02d" % (y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def transcripts(cdir, since, until):
    files = glob.glob(os.path.join(cdir, "projects", "**", "*.jsonl"), recursive=True)
    months, first, last, kept = collections.Counter(), None, None, 0
    for f in files:
        a = first_timestamp(f)
        if not a:
            continue
        b = common.to_local(os.path.getmtime(f))
        da, db = a.date().isoformat(), max(a, b).date().isoformat()
        if db < since or da > until:
            continue
        kept += 1
        da, db = max(da, since), min(db, until)
        for m in months_between(da, db):
            months[m] += 1
        first = da if not first or da < first else first
        last = db if not last or db > last else last
    return {"present": kept > 0, "files_total": len(files), "files_in_period": kept, "first_day": first, "last_day": last,
            "months": sorted(months)}


def stats_cache(cdir, since, until):
    p = os.path.join(cdir, "stats-cache.json")
    try:
        sc = json.load(open(p))
    except (OSError, ValueError):
        return {"present": False}
    days = sorted(x.get("date") for x in sc.get("dailyActivity", []) if x.get("date") and since <= x["date"] <= until)
    return {"present": bool(days), "days": len(days), "first_day": days[0] if days else None,
            "last_day": days[-1] if days else None, "months": sorted({d[:7] for d in days})}


def history(cdir, since, until):
    p = os.path.join(cdir, "history.jsonl")
    days = set()
    try:
        with open(p, errors="replace") as fh:
            for line in fh:
                try:
                    dt = common.to_local(json.loads(line).get("timestamp"))
                except (ValueError, AttributeError):
                    continue
                if dt and since <= dt.date().isoformat() <= until:
                    days.add(dt.date().isoformat())
    except OSError:
        return {"present": False}
    days = sorted(days)
    return {"present": bool(days), "days": len(days), "first_day": days[0] if days else None,
            "last_day": days[-1] if days else None, "months": sorted({d[:7] for d in days})}


def desktop(adir, folder, since, until):
    days, titled = [], 0
    for f in glob.glob(os.path.join(adir, folder, "*", "*", "local_*.json")):
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            continue
        dt = common.to_local(d.get("createdAt"))
        if not dt or not (since <= dt.date().isoformat() <= until):
            continue
        days.append(dt.date().isoformat())
        titled += bool(d.get("title"))
    days.sort()
    return {"present": bool(days), "sessions": len(days), "with_title": titled, "first_day": days[0] if days else None,
            "last_day": days[-1] if days else None, "months": sorted({d[:7] for d in days})}


def retention(cdir):
    try:
        return json.load(open(os.path.join(cdir, "settings.json"))).get("cleanupPeriodDays")
    except (OSError, ValueError, AttributeError):
        return None


def chat_export(dirs):
    """Find claude.ai export files by name. Opens zips only to list the names inside."""
    found = []
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        if os.path.exists(os.path.join(d, "conversations.json")):
            found.append({"path": os.path.join(d, "conversations.json"), "kind": "conversations.json", "usable": True})
        for z in sorted(glob.glob(os.path.join(d, "*.zip"))):
            try:
                names = zipfile.ZipFile(z).namelist()
            except (zipfile.BadZipFile, OSError):
                continue
            base = [os.path.basename(n) for n in names]
            if "conversations.json" in base:
                found.append({"path": z, "kind": "zip with conversations", "usable": True,
                              "size_mb": round(os.path.getsize(z) / 1e6, 1)})
            elif "users.json" in base or any(n.startswith("projects/") for n in names) or "memories.json" in base:
                found.append({"path": z, "kind": "export zip with projects or memories (fine to keep, but conversations are in another zip)", "usable": False})
        for m in sorted(glob.glob(os.path.join(d, "manifest-*.json"))):
            found.append({"path": m, "kind": "export manifest (list of download links, not the data)", "usable": False})
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--since", default=common.default_since())
    ap.add_argument("--until", default=common.default_until())
    ap.add_argument("--export-dir", action="append", default=[],
                    help="folder where the claude.ai export was saved; repeatable")
    a = ap.parse_args()
    cdir, adir, home = common.claude_dir(), common.app_dir(), os.path.expanduser("~")
    search = list(a.export_dir)
    if not search:
        for base in (os.path.join(home, "Downloads"), os.path.join(home, "Desktop")):
            search.append(base)
            try:  # one level down too: people often save the export in its own folder
                search += sorted(e.path for e in os.scandir(base) if e.is_dir() and not e.name.startswith("."))[:200]
            except OSError:
                pass
    src = {
        "claude_code_transcripts": transcripts(cdir, a.since, a.until),
        "claude_code_stats_cache": stats_cache(cdir, a.since, a.until),
        "claude_code_history": history(cdir, a.since, a.until),
        "desktop_code_sessions": desktop(adir, "claude-code-sessions", a.since, a.until),
        "desktop_cowork_sessions": desktop(adir, "local-agent-mode-sessions", a.since, a.until),
    }
    all_months = months_between(a.since, a.until)
    detail = set(src["claude_code_transcripts"].get("months", [])) | set(src["claude_code_stats_cache"].get("months", []))
    any_code = detail | set(src["claude_code_history"].get("months", [])) | set(src["desktop_code_sessions"].get("months", []))
    export = chat_export(search)
    out = {
        "period": [a.since, a.until],
        "system": platform.system(),
        "claude_dir": cdir, "claude_dir_exists": os.path.isdir(cdir),
        "desktop_app_dir": adir, "desktop_app_dir_exists": os.path.isdir(adir),
        "sources": src,
        "uses_claude_code": bool(any_code),
        "months_without_any_claude_code_trace": [m for m in all_months if m not in any_code] if any_code else [],
        "months_without_detail": [m for m in all_months if m in any_code and m not in detail],
        "months_with_daily_totals_only": sorted(set(src["claude_code_stats_cache"].get("months", [])) - set(src["claude_code_transcripts"].get("months", []))),
        "transcript_retention_days_setting": retention(cdir),
        "chat_export": {"searched": [d for d in search if os.path.isdir(d)][:3] + (["...and their subfolders"] if not a.export_dir else []), "found": export, "ready": any(x["usable"] for x in export)},
        "chrome_for_export": common.find_chrome(),
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
