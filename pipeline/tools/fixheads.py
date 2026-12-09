"""make the written heading "Woensdag 19=e d=o" of each day entry agree with the entry's date (wday.py numbers can be off where the weekday count slipped).
usage: fixheads.py 192 [file]   (run AFTER recut step1 on data/invNNN_before_join.json: before that the journey headings carry the true dates, not the raw labels)   Claude 2026-12-05"""
import json, re, sys, datetime as dt
v = sys.argv[1]; R = "C:/NTH/dejima-dagregisters-pipeline/data/"; p = sys.argv[2] if len(sys.argv) > 2 else R + "inv%s_before_join.json" % v
W = ["Maandag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]
D = json.load(open(p, encoding="utf-8")); n = 0
for e in D:
    if e.get("type") != "day" or not e.get("date"): continue
    L = [l for l in e["lines"] if not l["m"]]
    if not L: continue
    m = re.match(r"(\w+) (\d{1,2})=e d=o$", L[0]["t"].strip())
    if not m: continue
    d = dt.date.fromisoformat(e["date"][:10]); t = "%s %d=e d=o" % (W[d.weekday()], d.day)
    if L[0]["t"].strip() != t: print(e["date"], L[0]["t"], "->", t); L[0]["t"] = t; n += 1
json.dump(D, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("fixed", n)
