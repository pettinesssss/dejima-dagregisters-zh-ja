"""Four scans on one picture. usage: sheet.py 149 a 69 73 74 75  -> data/look/s149_a.jpg"""
import sys
from PIL import Image
v, n, *S = sys.argv[1:]; W = Image.new("RGB", (2000, 780 * ((len(S) + 1) // 2)))
for i, s in enumerate(S):
    im = Image.open("//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%s_full/NL-HaNA_1.04.21_%s_%04d.jpg" % (v, v, int(s))); im = im.resize((1000, int(im.height * 1000 / im.width))); W.paste(im, ((i % 2) * 1000, (i // 2) * 780))
W.save("C:/NTH/dejima-dagregisters-pipeline/data/look/s%s_%s.jpg" % (v, n), quality=82)
