"""Entries that begin with several days ("2 en 3=e d=o dynsdagh", "18: 19: en 20 d=o") are dated by the first of them. Run after ingest.py, before load_db.py; can be run again.
usage: first_day.py 090 [dry]"""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1]
E = json.load(open(P, encoding="utf-8"))
prev = None
for e in E:
    if e["type"] != "day": continue
    d = dt.date.fromisoformat(e["date"])
    m = re.match(r"\W*(?:den\W+)?((?:\d{1,2}(?!\d)\W{0,4}(?:(?:en?|de|r|ende|tot|a)\b)?\W{0,4}(?:en\b\W{0,3})?){2,9})\W*(?:en?|de)?\W{0,4}(?:d\W{0,2}o|dito|[a-z]{3,10}da)", e["lines"][0]["t"], re.I)
    if m:
        n = [int(x) for x in re.findall(r"\d+", m[1])]
        f = next((d - dt.timedelta(k) for k in range(1, 15) if (d - dt.timedelta(k)).day == n[0]), None)
        ok = d.day in n[1:] and f and (prev is None or f > prev) and (d - f).days < 12
        print("first day" if ok else "  LOOK", e["date"], "->", f if ok else "?", "|", e["lines"][0]["t"][:60])
        if ok: e["date"] = str(f)
    prev = d
if "dry" not in sys.argv: json.dump(E, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
