"""Text column of every scan measured on its own (config "text_x_scan"), for volumes where the right edge of the text wanders or a log without summaries stands inside.
usage: textx_scan.py 145 20-196 0.11,0.50 [97-107=0.07,0.54,1.0 ...]     (left start, right start; the right end is the median end of the text lines; scans given by hand last; 0 as a start = measured per scan)"""
import json, sys
R = "C:/NTH/dejima-dagregisters-pipeline/"; sys.path.insert(0, R + "src"); import layout
v, r, x = sys.argv[1:4]; a, b = map(int, r.split("-")); l, g = map(float, x.split(",")); D = {}
for s in range(a, b + 1):
    W, H, L = layout.parse(R + "data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%s_%04d.xml" % (v, v, s))
    e = sorted(q["x1"] / W for q in L if q["y"] > 0.09 * H and 0.49 < q["x0"] / W < 0.6 and 0.25 * W < q["x1"] - q["x0"] < 0.40 * W)
    med = lambda a, b, d: (lambda q: round(q[len(q) // 2], 3) if len(q) > 5 else d)(sorted(q["x0"] / W for q in L if q["y"] > 0.09 * H and a < q["x0"] / W < b and q["x1"] - q["x0"] > 0.2 * W))
    if len(e) > 5: D[str(s)] = [l or med(0.05, 0.3, 0.17), g or med(0.49, 0.62, 0.545), round(min(max(e[len(e) // 2], 0.84), 0.90) - 0.005, 3)]
for h in sys.argv[4:]:
    r, x = h.split("="); p = list(map(int, r.split("-")))
    for s in range(p[0], p[-1] + 1): D[str(s)] = [float(q) for q in x.split(",")]
P = R + "config/layout_override.json"; o = json.load(open(P, encoding="utf-8")); o.setdefault("text_x_scan", {})[v] = D
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(v, len(D), "scans", sorted({q[2] for q in D.values()}))
