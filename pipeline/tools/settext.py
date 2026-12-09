"""Put what the manuscript says over the first lines of an entry (bracketed days whose weekday column the HTR mixed up with the text).  stdin: date | number of text lines replaced (* = all) | new text, / = new line.  usage: settext.py 161 < data/set161.txt   (before vol_a)"""
import json, sys
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8"); P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1]
D = json.load(open(P, encoding="utf-8")); E = {}
for e in D: E[e["date"]] = e
for r in sys.stdin.read().split("\n"):
    if not r.strip(): continue
    d, k, t = [x.strip() for x in r.split("|", 2)]; L = E[d]["lines"]; m = [i for i, l in enumerate(L) if not l["m"]]; k = len(m) if k == "*" else int(k); t = [x.strip() for x in t.split(" / ")]; assert k <= len(m) and len(t) <= k, (d, len(m), len(t))
    print(d, "next:", L[m[k]]["t"][:60] if k < len(m) else "-")
    for q in range(k): L[m[q]]["t"] = t[q] if q < len(t) else ""
json.dump(D, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
