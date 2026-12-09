"""Set the text of single HTR lines before wday/split, read from the page image (heading words lost in stains).  Claude 2026-12-05
usage: python tools/xmlset.py 217 < data/xsNNN.txt     lines: scan side(L/R) y | new text      (nearest line on that side within .012 of y)
the first time a scan is touched its xml is copied to data/01_raw_htr_xs/invNNN/."""
import os, re, shutil, sys
TOL = float(os.environ.get("XS_TOL", .012)); v = sys.argv[1]; R = "C:/NTH/dejima-dagregisters-pipeline/data/"
src = R + "01_raw_htr/inv%s/" % v; bak = R + "01_raw_htr_xs/inv%s/" % v; os.makedirs(bak, exist_ok=True)
F = sorted(f for f in os.listdir(src) if f.endswith(".xml"))
for row in sys.stdin:
    row = row.split("#")[0].strip()
    if not row: continue
    k, new = [x.strip() for x in row.split("|", 1)]; s, side, y = k.split(); s = int(s); y = float(y); side = side == "R"
    f = src + F[s - 1]
    if not os.path.exists(bak + F[s - 1]): shutil.copy(f, bak + F[s - 1])
    x = open(f, encoding="utf-8").read(); w = int(re.search(r'imageWidth="(\d+)"', x)[1]); h = int(re.search(r'imageHeight="(\d+)"', x)[1])
    best = None
    for m in re.finditer(r"<TextLine.*?</TextLine>", x, re.S):
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]
        B = re.search(r'<Baseline points="([^"]+)"', m[0]); q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P
        yy = sum(p[1] for p in q) / len(q) / h; xx = min(p[0] for p in P) / w
        if (xx >= .5) == side and abs(yy - y) < TOL and (best is None or abs(yy - y) < best[0]): best = (abs(yy - y), m)
    if not best: print("NOT FOUND", row); continue
    m = best[1]; u = list(re.finditer(r"<Unicode>(.*?)</Unicode>", m[0], re.S))
    if not u: print("NO TEXT", row); continue
    old = u[-1][1]; seg = m[0][:u[-1].start(1)] + new + m[0][u[-1].end(1):]
    x = x[:m.start()] + seg + x[m.end():]; open(f, "w", encoding="utf-8").write(x); print(s, "LR"[side], y, repr(old), "->", repr(new))
