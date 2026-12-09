"""Cut lines or whole pages out of the manuscript scans and put them under one another in one picture.
usage: crop.py 086 "text of a line|another text"      lines whose transcription contains the text (add ctx=2 for two lines above and below)
       crop.py 086 p3 p32l p32r                       whole scan, left half, right half
       out=name.png (default p.png) ; pictures go to %TEMP%/nthimg. The scans stay in WSL (work/invNN_full); WSL must be running."""
import sys, glob, os, re
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from layout import *
from PIL import Image
D = os.environ.get("TEMP", "C:/Users/USER/AppData/Local/Temp") + "/nthimg/"
os.makedirs(D, exist_ok=True)
v, A = sys.argv[1], sys.argv[2:]
opt = dict(a.split("=", 1) for a in A if re.match(r"(ctx|out|w)=", a)); A = [a for a in A if not re.match(r"(ctx|out|w)=", a)]
SRC = "//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%d_full/" % int(v)
WID = int(opt.get("w", 1500)); out = []
open_scan = lambda n: Image.open(SRC + "NL-HaNA_1.04.21_%d_%s.jpg" % (int(v), n))
fit = lambda c: c.resize((WID, int(c.height * WID / c.width)))
for a in A:
    m = re.fullmatch(r"p(\d+)([lr]?)", a)
    if m:
        im = open_scan("%04d" % int(m[1])); w = im.width
        out.append(fit(im.crop({"": (0, 0, w, im.height), "l": (0, 0, w // 2 + 60, im.height), "r": (w // 2 - 60, 0, w, im.height)}[m[2]])))
        continue
    K = a.split("|")
    for x in sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml" % v)):
        W, H, L = parse(x)
        for l in L:
            if any(k in l["t"] for k in K):
                n, c = x[-8:-4], int(opt.get("ctx", 0)) * 62
                im = open_scan(n); k = im.width / W
                out.append(fit(im.crop([int(q * k) for q in (max(0, l["x0"] - 30), max(0, l["y"] - 75 - c), l["x1"] + 30, l["y"] + 45 + c)]))); print(n, l["t"])
if out:
    I = Image.new("RGB", (WID, sum(c.height + 10 for c in out)), "red"); y = 0
    for c in out: I.paste(c, (0, y)); y += c.height + 10
    I.save(D + opt.get("out", "p.png")); print(D + opt.get("out", "p.png"), I.size)
