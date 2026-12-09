"""Where lines begin, per half page (median clusters) -> values for text_x. usage: xhist.py 091 16-74"""
import sys, collections; sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from layout import parse
v, r = sys.argv[1], list(map(int, sys.argv[2].split("-"))); C = collections.Counter(); X = collections.Counter()
for s in range(r[0], r[1] + 1):
    W, H, L = parse("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%d_%04d.xml" % (v, int(v), s))
    for l in L:
        if len(l["t"]) > 8: C[round(l["x0"] / W, 2)] += 1; X[round(l["x1"] / W, 2)] += 1
print("starts", " ".join("%.2f:%d" % k for k in sorted(C.items()) if k[1] > 25)); print("ends  ", " ".join("%.2f:%d" % k for k in sorted(X.items()) if k[1] > 25))
