#!/usr/bin/env python3
"""Count sessions and chats per theme, from titles.

themes.json is written by Claude after reading the titles with the user:
  {"Macro theme": {"Micro theme": ["keyword", "regex fragment"], ...}, "Other macro": ["keyword", ...]}
Keywords are case-insensitive regular expressions. A title can fall in more than one theme.
Prints counts per theme and per source, and writes the titles no theme caught to --unmatched,
so the themes can be refined until the leftovers are few.
"""
import argparse
import collections
import json
import re


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("themes")
    ap.add_argument("titles", nargs="+", help="code_titles.tsv and/or chat_titles.tsv")
    ap.add_argument("--unmatched", help="file where titles without a theme are written")
    a = ap.parse_args()
    themes = json.load(open(a.themes))
    rules = []
    for macro, v in themes.items():
        if isinstance(v, dict):
            for micro, kws in v.items():
                rules.append((macro, micro, re.compile("|".join("(?:%s)" % k for k in kws), re.I)))
        else:
            rules.append((macro, None, re.compile("|".join("(?:%s)" % k for k in v), re.I)))
    rows = []
    for p in a.titles:
        with open(p) as fh:
            next(fh, None)
            for line in fh:
                parts = line.rstrip("\n").split("\t")
                if len(parts) >= 4:
                    rows.append((parts[0], parts[2], parts[-1]))
    macro_n = collections.defaultdict(collections.Counter)
    micro_n = collections.defaultdict(collections.Counter)
    left = []
    for src, proj, title in rows:
        text = title if src == "chat" else title + " " + proj
        hit = set()
        for macro, micro, rx in rules:
            if rx.search(text):
                hit.add(macro)
                if micro:
                    micro_n[macro + " / " + micro][src] += 1
        for m in hit:
            macro_n[m][src] += 1
        if not hit:
            left.append((src, title))
    fmt = lambda c: dict(c, total=sum(c.values()))
    out = {"titles": len(rows), "matched": len(rows) - len(left), "unmatched": len(left),
           "macro": {k: fmt(v) for k, v in sorted(macro_n.items(), key=lambda kv: -sum(kv[1].values()))},
           "micro": {k: fmt(v) for k, v in sorted(micro_n.items(), key=lambda kv: -sum(kv[1].values()))}}
    if a.unmatched:
        with open(a.unmatched, "w") as fh:
            for src, t in left:
                fh.write("%s\t%s\n" % (src, t))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
