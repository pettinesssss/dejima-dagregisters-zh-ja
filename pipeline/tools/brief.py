"""Short list of Sol's findings for judging: numbers and names only ("all": everything); other kinds are taken unseen. usage: brief.py 087 [from] [all]"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
v = sys.argv[1]; a = next((int(x) for x in sys.argv[2:] if x.isdigit()), 0)
F = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/05_sol/review%s.json" % v, encoding="utf-8"))
S = lambda t, n: re.sub(r"\s+", " ", t or "")[:n]
for i, f in enumerate(F):
    if i < a or not any(f["found"]) or (f["type"] not in ("number", "name") and "all" not in sys.argv): continue
    k = "zh" if f["found"][0] else "jp"
    print("%d %s%s %s | %s>%s | %s" % (i, f["type"][:3], f.get("sure"), S(f["nl"], 110), S(f[k], 40), S(f[k + "_fix"], 45), S(f.get("why"), 60)))
