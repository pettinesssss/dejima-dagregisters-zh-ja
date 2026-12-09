"""How readable is the transcription, scan by scan: share of words (4+ letters) that occur in the raw text of the good volumes 124, 125, 127, 128 at least 3 times. usage: quality.py 131 [131 ...]; about 80 is normal, under 60 is mostly guesses of the machine."""
import re, sys, glob, collections
from pathlib import Path
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding="utf-8")
R = Path("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr")
def words(p):
    t = " ".join(e.text or "" for e in ET.parse(p).iter() if e.tag.endswith("Unicode"))
    return [w.lower() for w in re.findall(r"[A-Za-z]{4,}", t)]
C = collections.Counter(w for v in ("124", "125", "127", "128") for p in (R / ("inv" + v)).rglob("*.xml") for w in words(p))
for v in sys.argv[1:]:
    L = []
    for p in sorted((R / ("inv" + v)).rglob("*.xml")):
        w = words(p); L.append("%d:%d" % (int(p.stem[-4:]), 100 * sum(C[x] >= 3 for x in w) // max(1, len(w))))
    print(v, " ".join(L))
