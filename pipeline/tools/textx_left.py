"""Text column of every scan measured on its own when the summaries stand LEFT of the text on both pages (config "text_x_scan", two numbers).  usage: textx_left.py 163 11-89   (then cutlook.sh ... with "0.16,0.64")"""
import json, sys
R = "C:/NTH/dejima-dagregisters-pipeline/"; sys.path.insert(0, R + "src"); import layout
v, r = sys.argv[1:3]; a, b = map(int, r.split("-")); D = {}
for s in range(a, b + 1):
    W, H, L = layout.parse(R + "data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%s_%04d.xml" % (v, v, s))
    med = lambda p, q: (lambda z: round(z[len(z) // 2], 3) if len(z) > 5 else None)(sorted(l["x0"] / W for l in L if l["y"] > 0.09 * H and p < l["x0"] / W < q and l["x1"] - l["x0"] > 0.15 * W))
    D[str(s)] = [med(0.08, 0.3), med(0.58, 0.74)]
m = [sorted(x[i] for x in D.values() if x[i])[len([x for x in D.values() if x[i]]) // 2] for i in (0, 1)]
for s, x in D.items(): D[s] = [x[0] or m[0], x[1] or m[1]]
P = R + "config/layout_override.json"; o = json.load(open(P, encoding="utf-8")); o.setdefault("text_x_scan", {})[v] = D; o["text_x"][v] = m
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(v, "median", m, "\n", " ".join("%s:%s/%s" % (s, *x) for s, x in D.items()))
