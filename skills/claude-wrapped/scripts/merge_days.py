#!/usr/bin/env python3
"""Join the active days of every source (code_stats.json, chat_stats.json) into the year's totals."""
import argparse
import collections
import datetime
import json

import common


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stats", nargs="+", help="code_stats.json and/or chat_stats.json")
    ap.add_argument("--out", help="also save the result to this file")
    a = ap.parse_args()
    days, per_source, msgs = set(), {}, collections.Counter()
    since = until = None
    for p in a.stats:
        d = json.load(open(p))
        per_source[p] = len(d.get("active_days", []))
        days |= set(d.get("active_days", []))
        for k, v in (d.get("day_messages") or {}).items():
            msgs[k] += v
        s, u = d.get("period", [None, None])
        since = s if not since or (s and s < since) else since
        until = u if not until or (u and u > until) else until
    st = common.streak(days)
    total = (datetime.date.fromisoformat(until) - datetime.date.fromisoformat(since)).days + 1 if since and until else None
    ds = sorted(days)
    res = {
        "period": [since, until], "days_in_period": total, "active_days": len(ds),
        "first_day": ds[0] if ds else None, "last_day": ds[-1] if ds else None,
        "streak": {"days": st[0], "start": st[1], "end": st[2]},
        "active_days_per_source": per_source,
        "by_month_active_days": sorted(collections.Counter(d[:7] for d in ds).items()),
        "by_weekday_active_days": sorted(collections.Counter(datetime.date.fromisoformat(d).weekday() for d in ds).items()),
        "record_days_by_messages_all_sources": sorted(((n, d) for d, n in msgs.items()), reverse=True)[:5],
    }
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
