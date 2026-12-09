"""Weekday headings the HTR misspelt badly ("Sordag", "Maardag", "Tingsteg", "Woensdig", "Vrijdig", "Zaturdig"): a line that is only such a word
(centred, x .25-.75) becomes the right weekday, so wday.py and the cut see it.  The xml before the change is kept in data/01_raw_htr/invNNN_prewd.
usage: wdnorm.py 207 41-69 [write]   Claude 2026-12-05"""
import difflib, re, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; a, b = map(int, sys.argv[2].split("-")); WR = sys.argv[-1] == "write"
R = Path("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr"); D = R / ("inv" + v); K = R / ("inv%s_prewd" % v)
N = ["Maandag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]; AL = {"Zondag": "Sondag", "Saturdag": "Zaturdag", "Maendag": "Maandag"}
if WR and not K.exists(): shutil.copytree(D, K)
n = 0
for s, f in enumerate(sorted(D.glob("*.xml")), 1):
    if not a <= s <= b: continue
    x = f.read_text(encoding="utf-8"); w = int(re.search(r'imageWidth="(\d+)"', x)[1])
    def g(m):
        global n
        u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = u[-1].strip() if u else ""
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; xs = sum(p[0] for p in P) / len(P) / w; xr = xs - .5 if xs >= .5 else xs
        c = re.sub(r"[\W\d_]+$", "", re.sub(r"^\W+", "", t))
        if not (3 < len(c) < 11 and re.fullmatch(r"[A-Za-z]+", c) and .12 < xr < .38 and c.lower().endswith(("dag", "dig", "deg", "teg", "dog", "dagh", "dage", "day"))): return m[0]
        r = max(N + list(AL), key=lambda q: difflib.SequenceMatcher(None, c.lower(), q.lower()).ratio()); sc = difflib.SequenceMatcher(None, c.lower(), r.lower()).ratio(); r = AL.get(r, r)
        if sc < .6 or c == r: return m[0]
        n += 1; print(s, "LR"[xs >= .5], t, "->", r, round(sc, 2))
        return m[0].replace("<Unicode>%s" % u[-1], "<Unicode>" + r) if WR else m[0]
    y = re.sub(r"<TextLine.*?</TextLine>", g, x, flags=re.S)
    if WR and y != x: f.write_text(y, encoding="utf-8")
print(n, "changed" if WR else "would change")
