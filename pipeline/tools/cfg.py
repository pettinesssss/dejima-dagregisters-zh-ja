"""Set values in config/layout_override.json. usage: cfg.py text_x 090 0.145,0.558,0.905   |   cfg.py skip 090 1-15"""
import json, sys
P = "C:/NTH/dejima-dagregisters-pipeline/config/layout_override.json"
o = json.load(open(P, encoding="utf-8"))
k, v, a = sys.argv[1:4]
o.setdefault(k, {})[v] = [float(x) for x in a.split(",")] if k == "text_x" else sorted({n for p in a.split(",") for n in range(int(p.split("-")[0]), int(p.split("-")[-1]) + 1)})
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(k, v, o[k][v])
