"""Add readings by eye to config/layout_override.json. usage: ov.py 082 changes.json
changes.json: {"date_fix": {"garbled line start": "what it means"}, "move": [{"from": date, "line": start, "to": date, "at": 0}], "merge": [[date, date]], "drop_fix": ["line start"]}"""
import json, sys
P = "C:/NTH/dejima-dagregisters-pipeline/config/layout_override.json"
v, J = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
o = json.load(open(P, encoding="utf-8"))
f = o["date_fix"].setdefault(v, {})
for k in J.get("drop_fix", []):
    f.pop(k, None)
f.update(J.get("date_fix", {}))
for k in ("move", "merge"):
    L = o.setdefault(k, {}).setdefault(v, [])
    L += [x for x in J.get(k, []) if x not in L]
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(v, len(f), "date fixes", len(o["move"][v]), "moves", len(o["merge"][v]), "merges")
