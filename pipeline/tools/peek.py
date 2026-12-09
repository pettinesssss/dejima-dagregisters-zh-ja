"""First lines of the transcription with their places. usage: peek.py 090 10-14,60 [max lines per scan]"""
import sys; sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from layout import parse
v, n = sys.argv[1], int((sys.argv + ["14"])[3])
for a in sys.argv[2].split(","):
    a = a.split("-")
    for s in range(int(a[0]), int(a[-1]) + 1):
        W, H, L = parse("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%d_%04d.xml" % (v, int(v), s)); print("##", s, len(L))
        for l in L[:n]: print(" %.3f-%.3f %.3f" % (l["x0"] / W, l["x1"] / W, l["y"] / H), l["t"][:80])
