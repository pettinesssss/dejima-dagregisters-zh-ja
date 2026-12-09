"""Pages read by a reader (data/reread/NNN/out/0010L.txt …) -> PageXML in data/01_raw_htr/invNNN, so that the normal split works on them. The machine's files are kept in data/01_raw_htr/invNNN_machine.
Main text stands at x 0.155 / 0.530, notes (lines "M| …") at 0.020 / 0.850, so use text_x 0.140,0.515,0.840. "word?" (doubt of the reader) becomes "word[?]"; [...] stays.
usage: reread_put.py 126"""
import re, shutil, sys
from pathlib import Path
from xml.sax.saxutils import escape
v = sys.argv[1]; R = Path("C:/NTH/dejima-dagregisters-pipeline/data"); X = R / "01_raw_htr" / ("inv" + v); K = R / "01_raw_htr" / ("inv" + v + "_machine"); O = R / "reread" / v / "out"
K.mkdir(exist_ok=True); n = 0; W, H = 5000, 3900
for s in sorted({p.stem[:4] for p in O.glob("*.txt")}):
    f = "NL-HaNA_1.04.21_%d_%s.xml" % (int(v), s); out = []
    if not (K / f).exists(): shutil.copy(X / f, K / f)
    for side, xm, xn in (("L", (.155, .470), (.020, .130)), ("R", (.530, .820), (.850, .980))):
        p = O / (s + side + ".txt")
        if not p.exists(): print("no page", s + side); continue
        L = [l.strip() for l in p.read_text(encoding="utf-8").split("\n") if l.strip() and l.strip() != "[column 2]"]
        m = sum(not l.startswith("M|") for l in L); k = j = 0; step = .82 / max(m, 1)
        for l in L:
            note = l.startswith("M|")
            if note: j += 1; l = l[2:].strip()
            else: k += 1; j = 0
            l = re.sub(r"(?<=[\w.:„\"'=])\?(?=[\s,.;:/)]|$)", "[?]", l)
            y = int(H * (.1 + step * (k - 1 + min(.9, .12 * j)))); a, b = (int(W * q) for q in (xn if note else xm)); n += 1
            if l: out.append('<TextLine id="r%d"><Coords points="%d,%d %d,%d %d,%d %d,%d"/><Baseline points="%d,%d %d,%d"/><TextEquiv><Unicode>%s</Unicode></TextEquiv></TextLine>' % (n, a, y - 40, b, y - 40, b, y + 10, a, y + 10, a, y, b, y, escape(l)))
    (X / f).write_text('<?xml version="1.0" encoding="UTF-8"?><PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15"><Page imageFilename="%s" imageWidth="%d" imageHeight="%d"><TextRegion id="r0"><Coords points="0,0 %d,0 %d,%d 0,%d"/>%s</TextRegion></Page></PcGts>' % (f.replace(".xml", ".jpg"), W, H, W, W, H, H, "".join(out)), encoding="utf-8")
print(v, "lines", n)
