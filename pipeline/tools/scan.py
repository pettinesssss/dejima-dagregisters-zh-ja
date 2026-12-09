"""A scan as a small picture for a look. usage: scan.py 144 44 153 ...  -> data/look/144_0044.jpg"""
import sys
from PIL import Image
for p in sys.argv[2:]:
    im = Image.open("//wsl.localhost/Ubuntu-24.04/home/USER/nth-htr/work/inv%s_full/NL-HaNA_1.04.21_%s_%04d.jpg" % (sys.argv[1], sys.argv[1], int(p))).convert("RGB"); im.thumbnail((1700, 1300)); im.save("C:/NTH/dejima-dagregisters-pipeline/data/look/%s_%04d.jpg" % (sys.argv[1], int(p)), quality=85); print(p, im.size)
