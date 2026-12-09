"""Crop the scan around every HTR line that matches a regex.  usage: linecrop.py 153 "139: 9: 4" [lines above px] [below px] -> data/look/lcNNN_k.jpg"""
import glob, re, sys
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); v, q = sys.argv[1:3]; a, b = [int(x) for x in (sys.argv[3:] + ["250", "250"])[:2]]; k = 0
for f in sorted(glob.glob(f"C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv{v}/*.xml")):
    for m in re.finditer(r"<TextLine.*?</TextLine>", open(f, encoding="utf8").read(), re.S):
        u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S)
        if not u or not re.search(q, u[-1]): continue
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; X = [p[0] for p in P]; Y = [p[1] for p in P]
        n = re.search(r"_(\d{4})\.xml", f)[1]; im = Image.open(f"//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv{v}_full/NL-HaNA_1.04.21_{v}_{n}.jpg")
        im = im.crop((max(0, min(X)-200), max(0, min(Y)-a), min(im.width, max(X)+300), min(im.height, max(Y)+b))); im.thumbnail((1900, 1500)); im.save(f"C:/NTH/dejima-dagregisters-pipeline/data/look/lc{v}_{k}.jpg"); print(k, n, u[-1]); k += 1
