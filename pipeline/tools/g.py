"""Find glossary rows by any text (Dutch, Chinese). usage: g.py brasman 出雲守 ..."""
import sys; sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import glossary
for w in sys.argv[1:]:
    print("#", w, " ;; ".join("%s = %s" % (a.split("/")[0].strip(), z) for a, z, j, n in glossary() if w.lower() in (a + z + n).lower())[:400] or "-")
