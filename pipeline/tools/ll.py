"""lines of entries. usage: ll.py 141 1731-02-27:0-40 1731-03-19 ..."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
E = {e["date"]: e for e in json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8"))}
for a in sys.argv[2:]:
    d, _, r = a.partition(":"); L = E[d]["lines"]; x, y = (map(int, r.split("-")) if r else (0, len(L))); print("=====", d, len(L))
    for k in range(x, min(y + 1, len(L))): print(k, ("M|" if L[k]["m"] else "") + L[k]["t"][:90])
