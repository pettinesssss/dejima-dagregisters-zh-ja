"""set duplicate scans aside: copy the xml to data/01_raw_htr_dup/invNNN/ and remove the TextLines in place (scan numbers stay).  usage: stripdup.py 189 81-100   Claude 2026-12-05"""
import os, re, shutil, sys
v, rg = sys.argv[1], sys.argv[2]; a, b = map(int, rg.split("-")); R = "C:/NTH/dejima-dagregisters-pipeline/data/"
src = R + "01_raw_htr/inv%s/" % v; dst = R + "01_raw_htr_dup/inv%s/" % v; os.makedirs(dst, exist_ok=True)
for s in range(a, b + 1):
    f = "NL-HaNA_1.04.21_%s_%04d.xml" % (v, s); p = src + f
    if not os.path.exists(p): print("missing", f); continue
    if not os.path.exists(dst + f): shutil.copy2(p, dst + f)
    x = open(p, encoding="utf-8").read(); n = len(re.findall(r"<TextLine\b", x))
    x = re.sub(r"<TextLine\b.*?</TextLine>\s*", "", x, flags=re.S)
    open(p, "w", encoding="utf-8").write(x); print(f, "lines removed", n)
