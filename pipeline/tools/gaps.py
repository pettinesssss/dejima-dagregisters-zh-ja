"""For every gap in the dates: lines of the entry before it that may start one of the missing days. usage: gaps.py 123"""
import datetime as dt, difflib, json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
E = [e for e in json.load(open("data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8")) if e["date"]]
D = "maandagh dingsdagh woensdagh donderdagh vrijdagh saturdagh sondagh".split()
for a, b in zip(E, E[1:]):
    x, y = dt.date.fromisoformat(a["date"]), dt.date.fromisoformat(b["date"]); M = [x + dt.timedelta(k) for k in range(1, (y - x).days)]
    if not M: continue
    print("##", a["date"], "->", b["date"], len(a["lines"]), "lines")
    L = [l["t"] for l in a["lines"] if not l["m"]]
    for k, t in enumerate(L[1:], 1):
        w = re.findall(r"[a-z]+", t.lower()[:22]); n = re.match(r"\W{0,3}(\d{1,2})\D", t + " ")
        s = max([difflib.SequenceMatcher(None, w[0] if w else "", D[m.weekday()]).ratio() for m in M] + [0]) if w and len(w[0]) > 4 else 0
        if n and int(n[1]) in [m.day for m in M] and not re.match(r"\W{0,3}\d+\W*(?:p|ps|stx|th|kis|uur|uir|cat|pic|a \d|â)", t.lower()) or s > .68 or re.search(r"\bd.{0,2}o\b", t[:14]): print("  ", k, t[:75])
