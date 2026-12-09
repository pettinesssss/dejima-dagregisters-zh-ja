"""For tools/dcol.py: the date column and the start of the text of one scan, with the height (y x 1000) of each HTR line written beside it
(red = a date dcol.py found, blue = text).  Read the dates the HTR lost off the picture and put them in data/dcolNNN.txt as "+ scan L|R .yyy date".
usage: dcolsee.py 1614 3 [out.jpg]      (DCOL_X as for dcol.py; picture to data/look/dcs.jpg unless out given)  Claude 2026-12-06"""
import os, re, sys, glob
from PIL import Image, ImageDraw, ImageFont
v, s = sys.argv[1], int(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else "C:/NTH/dejima-dagregisters-pipeline/data/look/dcs.jpg"
HX = float(os.environ.get("DCOL_X", .3))
f = sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml" % v))[s - 1]; x = open(f, encoding="utf-8").read()
W = int(re.search(r'imageWidth="(\d+)"', x)[1]); H = int(re.search(r'imageHeight="(\d+)"', x)[1])
im = Image.open("//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%s_full/NL-HaNA_1.04.21_%s_%04d.jpg" % (int(v), int(v), s)).convert("RGB")
k = im.size[0] / W; sides = [(0, W)] if W < 3000 else [(0, W // 2), (W // 2, W)]
DT = re.compile(r"^\W{0,3}\d{1,2}(?!\d)")
parts = []
for i, (x0s, x1s) in enumerate(sides):
    cw = int((x1s - x0s) * min(.75, HX + .3)); crop = im.crop((int(x0s * k), 0, int((x0s + cw) * k), im.size[1])); d = ImageDraw.Draw(crop)
    fnt = ImageFont.truetype("arial.ttf", max(28, int(crop.size[1] / 90)))
    for m in re.finditer(r"<TextLine\b.*?</TextLine>", x, re.S):
        t = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = (t[-1] if t else "").strip()
        if not t: continue
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; B = re.search(r'<Baseline points="([^"]+)"', m[0])
        q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P; y = sum(p[1] for p in q) / len(q) / H; xa = min(p[0] for p in P); xm = (xa + max(p[0] for p in P)) / 2
        if not (x0s <= xm < x1s): continue
        sx = (xa - x0s) / (x1s - x0s); col = (220, 0, 0) if sx < HX and DT.match(t) else (0, 60, 220)
        yy = int(y * H * k); xx = int((xa - x0s) * k); d.line([(xx - 30, yy), (xx - 4, yy)], fill=col, width=4); d.text((max(0, xx - 120), yy - 34), "%d" % round(y * 1000), fill=col, font=fnt)
    parts.append(crop)
Wt = sum(p.size[0] for p in parts) + 20 * (len(parts) - 1); img = Image.new("RGB", (Wt, parts[0].size[1]), "white"); xo = 0
for p in parts: img.paste(p, (xo, 0)); xo += p.size[0] + 20
img.thumbnail((1500, 1500)); img.save(out, quality=88); print(out, img.size)
