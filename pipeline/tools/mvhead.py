"""Move weekday heading lines from a later entry to the end of the one before it, when a bracket ran over more days than the cut saw; the earlier entry gets the last date moved.
usage: mvhead.py 157 "1746-12-26>1746-12-29:2" ...   (first 2 lines of the 12-29 entry go to the 12-26 entry)"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8"); v, *q = sys.argv[1:]; p = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % v
D = json.load(open(p, encoding="utf-8")); E = {e["date"]: e for e in D}
for x in q:
    a, b, n = re.match(r"(\S+)>(\S+):(\d+)$", x).groups(); n = int(n); A, B = E[a], E[b]
    h = B["lines"][:n]; assert all(re.match(r"\S+dag", l["t"]) for l in h), [l["t"] for l in h]
    k = max([i for i, l in enumerate(A["lines"]) if re.match(r"\S+dag ", l["t"])] + [-1]) + 1
    A["lines"][k:k] = h; B["lines"] = B["lines"][n:]
    A["date"] = "%s%02d" % (b[:8] if int(re.search(r"(\d+)", h[-1]["t"]).group(1)) < int(b[8:]) else a[:8], int(re.search(r"(\d+)", h[-1]["t"]).group(1)))
    print(A["date"], "|", " ¦ ".join(l["t"] for l in A["lines"])[:140]); print("   ", B["date"], "|", " ¦ ".join(l["t"] for l in B["lines"])[:80])
json.dump(D, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
