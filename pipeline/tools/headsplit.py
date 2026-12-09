"""day entries whose first line is a weekday written with a dot and the day's text on the same line ("Vrydag. 20 kwam een ..."):
make it the heading "Vrijdag 20=e d=o" and put the rest on its own line.  usage: headsplit.py 214 [write]   (on data/02_parsed_entries/invNNN.json, after fincut/fixheads)   Claude 2026-12-05"""
import json, re, sys, datetime as dt
v = sys.argv[1]; p = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % v
W = ["Maandag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]
D = json.load(open(p, encoding="utf-8")); n = 0
for e in D:
    if e.get("type") != "day" or not e.get("date") or "date_end" in e and e["date_end"]: continue
    L = [l for l in e["lines"] if not l["m"]]
    if not L: continue
    m = re.match(r"^(\w{4,11})s?\.\s*(.*)$", L[0]["t"].strip())
    d = dt.date.fromisoformat(e["date"][:10]); w = W[d.weekday()]
    if not m or m[1][0].lower() != w[0].lower() or m[1].lower()[:2] not in (w.lower()[:2], "vr", "za", "zo", "so"): continue
    rest = re.sub(r"^[^\w]*(?:afge\W*)?\d{0,2}\b\W*", "", m[2]).strip()
    print(e["date"], "|", L[0]["t"][:60], "->", rest[:50])
    k = e["lines"].index(L[0]); e["lines"][k] = dict(L[0], t="%s %d=e d=o" % (w, d.day))
    if rest: e["lines"].insert(k + 1, dict(L[0], t=rest))
    n += 1
if "write" in sys.argv: json.dump(D, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("split", n)
