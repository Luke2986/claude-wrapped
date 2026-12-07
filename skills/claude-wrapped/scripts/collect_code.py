#!/usr/bin/env python3
"""Step 5 of the Wrapped: aggregate Claude Code and desktop app activity.

Reads transcripts, stats-cache.json and the desktop app session metadata.
Writes two files in --out-dir:
  code_stats.json   counts only (safe to quote on cards)
  code_titles.tsv   session titles with project folder names (keep local, may hold private names)
Message text is never written anywhere. A few fixed words are counted for the "curiosities" card.
"""
import argparse
import collections
import glob
import json
import os
import re

import common

C = collections.Counter
COUNTED_WORDS = ["grazie", "thanks", "thank you", "per favore", "please", "scusa", "sorry", "no,", "perfetto", "perfect",
                 "non funziona", "doesn't work", "not working"]
SKIP_PREFIX = ("<local-command", "<system-reminder", "<task-notification", "<scheduled-task", "Caveat:", "<bash-")


def proj_name(cwd, home):
    if not cwd:
        return "(unknown)"
    cwd = re.sub(r"[/\\]\.claude[/\\]worktrees[/\\].*", "", cwd)
    if "scratch-workspaces" in cwd or "local-agent-mode" in cwd:
        return "(no folder)"
    if cwd.rstrip("/\\") == home.rstrip("/\\"):
        return "(home)"
    return os.path.basename(cwd.rstrip("/\\")) or "(unknown)"


def clean_model(m):
    m = re.sub(r"\[.*?\]$", "", str(m))
    return re.sub(r"-\d{8}$", "", m)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--since", default=common.default_since())
    ap.add_argument("--until", default=common.default_until())
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--exclude", default="", help="regex; session titles that match are not written")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    home, cdir, adir = os.path.expanduser("~"), common.claude_dir(), common.app_dir()
    excl = re.compile(a.exclude, re.I) if a.exclude else None
    ok = lambda day: a.since <= day <= a.until

    seen_uuid, seen_msg = set(), set()
    day = collections.defaultdict(C)
    day_sessions = collections.defaultdict(set)
    proj = collections.defaultdict(C)
    proj_sessions, proj_days = collections.defaultdict(set), collections.defaultdict(set)
    tools, skills, agents, mcp, slash, models = C(), C(), C(), C(), C(), C()
    tokens, hours, weekdays, ext, bash, counted = C(), C(), C(), C(), C(), C()
    sess_span, sess_prompts, sess_proj, file_titles = {}, C(), {}, {}
    interrupts = prompt_words = 0

    for f in glob.glob(os.path.join(cdir, "projects", "**", "*.jsonl"), recursive=True):
        stem = os.path.splitext(os.path.basename(f))[0]
        try:
            fh = open(f, errors="replace")
        except OSError:
            continue
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            t = d.get("type")
            if t in ("summary", "custom-title", "ai-title"):
                title = d.get("summary") or d.get("customTitle") or d.get("aiTitle") or d.get("title")
                if title:
                    file_titles[d.get("sessionId") or stem] = str(title)
                continue
            if t not in ("user", "assistant") or d.get("uuid") in seen_uuid:
                continue
            seen_uuid.add(d.get("uuid"))
            dt = common.to_local(d.get("timestamp"))
            if not dt:
                continue
            dy = dt.date().isoformat()
            if not ok(dy):
                continue
            sid, side = d.get("sessionId") or stem, d.get("isSidechain")
            p = proj_name(d.get("cwd"), home)
            msg = d.get("message") or {}
            content = msg.get("content")
            if not side:
                lo, hi = sess_span.get(sid, (dt, dt))
                sess_span[sid] = (min(lo, dt), max(hi, dt))
                sess_proj.setdefault(sid, p)
            if t == "user":
                if d.get("isMeta") or side:
                    continue
                text = None
                if isinstance(content, str):
                    text = content
                elif isinstance(content, list):
                    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                        continue
                    text = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
                if not text:
                    continue
                if "[Request interrupted" in text:
                    interrupts += 1
                    continue
                m = re.search(r"<command-name>/?([^<]+)</command-name>", text)
                if m:
                    slash[m.group(1).strip()] += 1
                    continue
                if text.lstrip().startswith(SKIP_PREFIX):
                    continue
                if "<system-reminder>" in text:
                    text = re.sub(r"<system-reminder>[\s\S]*?</system-reminder>", " ", text)
                day[dy]["prompts"] += 1
                day[dy]["messages"] += 1
                day_sessions[dy].add(sid)
                proj[p]["prompts"] += 1
                proj_sessions[p].add(sid)
                proj_days[p].add(dy)
                sess_prompts[sid] += 1
                hours[dt.hour] += 1
                weekdays[dt.weekday()] += 1
                prompt_words += len(text.split())
                low = text.lower()
                for k in COUNTED_WORDS:
                    if k in low:
                        counted[k] += 1
            else:
                mid = msg.get("id")
                if mid and mid not in seen_msg:
                    seen_msg.add(mid)
                    us = msg.get("usage") or {}
                    tokens["input"] += us.get("input_tokens", 0) or 0
                    tokens["output"] += us.get("output_tokens", 0) or 0
                    model = msg.get("model")
                    if model and model != "<synthetic>":
                        models[clean_model(model)] += 1
                    day[dy]["messages"] += 1
                if isinstance(content, list):
                    for b in content:
                        if not isinstance(b, dict) or b.get("type") != "tool_use":
                            continue
                        n, inp = b.get("name", "?"), b.get("input") or {}
                        day[dy]["tool_calls"] += 1
                        proj[p]["tool_calls"] += 1
                        if n.startswith("mcp__"):
                            srv = n.split("__")[1] if n.count("__") >= 2 else n
                            mcp[srv] += 1
                            tools["mcp:" + srv] += 1
                        else:
                            tools[n] += 1
                        if n == "Skill":
                            skills[str(inp.get("skill"))] += 1
                        elif n in ("Agent", "Task"):
                            agents[str(inp.get("subagent_type") or "general-purpose")] += 1
                        elif n in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                            ext[os.path.splitext(str(inp.get("file_path", "")))[1].lower() or "(none)"] += 1
                        elif n == "Bash":
                            c = str(inp.get("command", "")).strip().split()
                            if c:
                                bash[os.path.basename(c[0])] += 1
        fh.close()

    # stats-cache: daily totals that survive after old transcripts are cleaned up
    cache_days, cache = {}, {"present": False}
    try:
        sc = json.load(open(os.path.join(cdir, "stats-cache.json")))
        cache_days = {x["date"]: x for x in sc.get("dailyActivity", []) if x.get("date") and ok(x["date"])}
        cm = C()
        for x in sc.get("dailyModelTokens", []):
            if x.get("date") and ok(x["date"]):
                for m, v in (x.get("tokensByModel") or {}).items():
                    cm[clean_model(m)] += v
        if cache_days:
            ds = sorted(cache_days)
            cache = {"present": True, "range": [ds[0], ds[-1]], "active_days": len(ds),
                     "messages": sum(x.get("messageCount", 0) for x in cache_days.values()),
                     "sessions": sum(x.get("sessionCount", 0) for x in cache_days.values()),
                     "tool_calls": sum(x.get("toolCallCount", 0) for x in cache_days.values()),
                     "models_by_tokens": cm.most_common()}
    except (OSError, ValueError, KeyError, TypeError):
        pass

    def meta(folder):
        rows = []
        for f in glob.glob(os.path.join(adir, folder, "*", "*", "local_*.json")):
            try:
                d = json.load(open(f))
            except (OSError, ValueError):
                continue
            lo = common.to_local(d.get("createdAt"))
            if not lo or not ok(lo.date().isoformat()):
                continue
            hi = common.to_local(d.get("lastActivityAt")) or lo
            rows.append({"title": d.get("title"), "proj": proj_name(d.get("originCwd") or d.get("cwd"), home),
                         "day": lo.date().isoformat(), "minutes": max(0, round((hi - lo).total_seconds() / 60)),
                         "model": clean_model(d.get("model")) if d.get("model") else None, "effort": d.get("effort"),
                         "scheduled": bool(d.get("scheduledTaskId")), "hour": lo.hour, "weekday": lo.weekday()})
        return rows

    code_meta, cowork_meta = meta("claude-code-sessions"), meta("local-agent-mode-sessions")

    day_messages = {d: v["messages"] for d, v in day.items()}
    for d, x in cache_days.items():
        day_messages[d] = max(day_messages.get(d, 0), x.get("messageCount", 0) or 0)
    active = sorted(set(day_messages) | {r["day"] for r in code_meta} | {r["day"] for r in cowork_meta})
    st = common.streak(active)
    wk = sum(weekdays.values())
    all_models = C(models)
    for r in code_meta + cowork_meta:
        if r["model"]:
            all_models[r["model"]] += 0
    for m, _ in cache.get("models_by_tokens", []):
        all_models[m] += 0

    def summary(rows):
        if not rows:
            return {"sessions": 0}
        return {"sessions": len(rows), "range": [min(r["day"] for r in rows), max(r["day"] for r in rows)],
                "by_project": C(r["proj"] for r in rows).most_common(40),
                "by_model": C(r["model"] for r in rows if r["model"]).most_common(),
                "by_effort": C(str(r["effort"]) for r in rows if r["effort"]).most_common(),
                "scheduled": sum(r["scheduled"] for r in rows),
                "by_weekday": sorted(C(r["weekday"] for r in rows).items()),
                "by_hour": sorted(C(r["hour"] for r in rows).items())}

    res = {
        "period": [a.since, a.until],
        "note": "Counts only. weekday 0 = Monday. Project names are folder names: check them against the user's privacy choices.",
        "transcripts": {
            "present": bool(day), "range": [min(day), max(day)] if day else None, "sessions": len(sess_span),
            "prompts": sum(v["prompts"] for v in day.values()), "tool_calls": sum(v["tool_calls"] for v in day.values()),
            "prompt_words": prompt_words, "interrupts": interrupts, "tokens": dict(tokens),
            "models_by_messages": models.most_common(),
            "projects": [{"name": p, "prompts": v["prompts"], "sessions": len(proj_sessions[p]), "days": len(proj_days[p]),
                          "tool_calls": v["tool_calls"]} for p, v in sorted(proj.items(), key=lambda kv: -kv[1]["prompts"])[:40]],
            "tools": tools.most_common(40), "skills": skills.most_common(40), "agents": agents.most_common(25),
            "mcp_servers": mcp.most_common(25), "slash_commands": slash.most_common(30),
            "edited_file_extensions": ext.most_common(25), "terminal_commands": bash.most_common(25),
            "counted_words": counted.most_common(),
            "by_hour": sorted(hours.items()), "by_weekday": sorted(weekdays.items()),
            "weekend_share": round((weekdays[5] + weekdays[6]) / wk, 3) if wk else None,
            "longest_sessions_hours": sorted((round((hi - lo).total_seconds() / 3600, 1) for lo, hi in sess_span.values()), reverse=True)[:5],
            "most_prompts_in_a_session": [n for _, n in sess_prompts.most_common(5)],
        },
        "stats_cache": cache,
        "desktop_code": summary(code_meta),
        "desktop_cowork": summary(cowork_meta),
        "all_models_seen": sorted(all_models),
        "active_days": active,
        "active_days_count": len(active),
        "streak": {"days": st[0], "start": st[1], "end": st[2]},
        "day_messages": day_messages,
        "record_days_by_messages": sorted(((n, d) for d, n in day_messages.items()), reverse=True)[:5],
        "by_month_active_days": sorted(C(d[:7] for d in active).items()),
    }
    json.dump(res, open(os.path.join(a.out_dir, "code_stats.json"), "w"), ensure_ascii=False, indent=1)

    skipped = n = 0
    with open(os.path.join(a.out_dir, "code_titles.tsv"), "w") as fh:
        fh.write("source\tday\tproject\ttitle\n")
        rows = [("code", r["day"], r["proj"], r["title"]) for r in code_meta] + \
               [("cowork", r["day"], r["proj"], r["title"]) for r in cowork_meta]
        if not code_meta:
            for sid, title in file_titles.items():
                if sid in sess_span:
                    rows.append(("code", sess_span[sid][0].date().isoformat(), sess_proj.get(sid, ""), title))
        for src, dy, p, title in sorted(rows, key=lambda r: r[1]):
            if not title:
                continue
            if excl and excl.search(str(title)):
                skipped += 1
                continue
            fh.write("%s\t%s\t%s\t%s\n" % (src, dy, p, re.sub(r"\s+", " ", str(title))))
            n += 1
    print(json.dumps({"written": [os.path.join(a.out_dir, "code_stats.json"), os.path.join(a.out_dir, "code_titles.tsv")],
                      "titles": n, "titles_skipped_by_exclude": skipped, "active_days": len(active),
                      "transcript_sessions": len(sess_span), "desktop_code_sessions": len(code_meta),
                      "desktop_cowork_sessions": len(cowork_meta)}))


if __name__ == "__main__":
    main()
