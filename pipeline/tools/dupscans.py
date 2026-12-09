"""Scans that were photographed twice: neighbouring scans with nearly the same transcription. usage: dupscans.py 082 083 ..."""
import sys, glob, re
from difflib import SequenceMatcher
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from layout import parse
for v in sys.argv[1:]:
    T = []
    for x in sorted(glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/*.xml" % v)):
        W, H, L = parse(x)
        T.append((int(re.search(r"_(\d+)\.xml$", x)[1]), {w for l in L for w in re.findall(r"\w{6,}", l["t"].lower())}))
    for a in range(len(T)):
        for b in range(a + 1, min(a + 3, len(T))):
            A, B = T[a][1], T[b][1]
            if min(len(A), len(B)) > 25 and len(A & B) / min(len(A), len(B)) > 0.45:
                print(v, T[a][0], T[b][0], "%.2f" % (len(A & B) / min(len(A), len(B))))
