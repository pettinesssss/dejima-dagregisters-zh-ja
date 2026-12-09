"""Volumes where the diarist counts the weekdays wrongly (147): day numbers are followed, the weekday words become the real ones, so that split.sh can work as usual.
Prints every step that is not one day. With "write" the corrected lines go into data/01_raw_htr/invNNN (originals in invNNN_orig).
usage: wkfix.py 147 1736-10-24 15 136 [78-89 ...] [fix=scan:L:wrongnumber[@height]:right ...] (right 0 = not a day) [write]"""
import re, shutil, sys
from datetime import date, timedelta
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); R = Path("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr")
v, d0, a, b = sys.argv[1], date.fromisoformat(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); WRITE = "write" in sys.argv
skip = [tuple(map(int, x.split("-"))) for x in sys.argv[5:] if re.fullmatch(r"\d+-\d+", x)]
FIX = {tuple(x[4:].split(":")[:3]): int(x.split(":")[3]) for x in sys.argv[5:] if x.startswith("fix=")}
ORIG = R / ("inv%s_orig" % v); SRC = ORIG if ORIG.exists() else R / ("inv" + v)
NAMES = "Maandag Dingsdag Woensdag Donderdag Vrijdag Saturdag Sondag".split()
WD = r"(?:ma+n|di[ny]g?s|w?[wv]?[oe]{1,2}n?d?e?[rn]?s|don+d?er|vr[ijy]{1,2}|sat?[tue]r|sa+t[eu]r|stat[ue]r|[sz]on)\w{0,2}d\w{0,6}"
ONLY = re.compile(r"(?i)^\W*%s\W*$" % WD)
NUM = re.compile(r"(?i)^(\W*(?:p.?s |den |[A-Z] )?)(\d{1,4}|p.?mo)(?!\d)((?:\W|:n|e\b|½|¼){0,6}(?:dito|ditto|d\W{0,3}[o0e]\b|do\b|_\W{0,3}o\b|per\b|P„s|M:|\W*%s))" % WD)
DOTS = re.compile(r"(?i)^(\W*)(\d{1,2})(\W{2,30}%s.*)$" % WD)
files = sorted(SRC.glob("*.xml")); H = []
for s in range(a, b + 1):
    if any(x <= s <= y for x, y in skip): continue
    x = files[s - 1].read_text(encoding="utf-8"); w = int(re.search(r'imageWidth="(\d+)"', x)[1]); h = int(re.search(r'imageHeight="(\d+)"', x)[1]); L = []
    for i, m in enumerate(re.finditer(r"<TextLine.*?</TextLine>", x, re.S)):
        u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = u[-1].strip() if u else ""
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; B = re.search(r'<Baseline points="([^"]+)"', m[0])
        q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P; L.append((int(min(p[0] for p in P) >= .495 * w), sum(p[1] for p in q) / len(q) / h, min(p[0] for p in P) / w, t, i))
    for side, y, xx, t, i in sorted(L):
        if y < .13: continue
        if ONLY.match(t) and len(t) < 18: H.append([s, "LR"[side], y, t, "w", None, i])
        else:
            m = NUM.match(t) or DOTS.match(t)
            if m and (.1 < xx < .24 if side == 0 else .495 < xx < .62): H.append([s, "LR"[side], y, t, "n", 1 if m[2].lower().startswith("p") else int(m[2]), i])
# catchwords: a weekday at the foot followed by the same on the next page
K = [h for k, h in enumerate(H) if not (h[4] == "w" and h[2] > .86)]
cut = {(h[0], h[6]) for h in H if h[4] == "w" and h[2] > .86}
d = d0 - timedelta(1); D = {}; pend = []
for h in K:
    if h[4] == "w": pend.append(h); continue
    h[5] = FIX.get((str(h[0]), h[1], "%d@%.2f" % (h[5], h[2])), h[5])
    n = FIX.get((str(h[0]), h[1], str(h[5])), h[5])
    if n == 0: continue
    if not pend and n != (d + timedelta(1)).day and (str(h[0]), h[1], str(h[5])) not in FIX and not re.search(r"(?i)%s(?=\W|$)" % WD, h[3][:45]) and not (re.search("(?i)dito", h[3][:12]) and n > d.day):
        print("  (not a day)", h[0], h[1], round(h[2], 2), h[3][:40], "after", d); continue
    c = next((d + timedelta(j) for j in range(1, 16) if (d + timedelta(j)).day == n), None)
    if not c:
        print("?? ", h[0], h[1], round(h[2], 2), h[3][:40], "after", d); c = d + timedelta(1) if pend else None
        if not c: continue
    if (c - d).days != 1: print("+%d " % (c - d).days, h[0], h[1], round(h[2], 2), h[3][:40], d, "->", c)
    if len(pend) > 1: print("   headings without number:", [(p[0], p[1], p[3]) for p in pend[:-1]], "before", c)
    for j, p in enumerate(pend): D[p[0], p[6]] = c - timedelta(len(pend) - 1 - j)
    D[h[0], h[6]] = c; d = c; pend = []
print(len(D), "lines, last", d, "left over", pend)
if WRITE:
    if not ORIG.exists(): shutil.copytree(R / ("inv" + v), ORIG)
    for s in {k[0] for k in D} | {k[0] for k in cut}:
        x = files[s - 1].read_text(encoding="utf-8"); n = [-1]
        def f(m):
            n[0] += 1; c = D.get((s, n[0]))
            if (s, n[0]) in cut: return ""
            if not c: return m[0]
            u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = u[-1]; w = NAMES[c.weekday()]
            if ONLY.match(t.strip()): z = w
            else: z = re.sub(r"(?i)\b%s(?=\W|$)" % WD, w, re.sub(r"(?i)\d{1,4}|p.?mo", str(c.day), t, count=1), count=1) if re.search(r"(?i)^\W*.{0,32}?\b%s(?=\W|$)" % WD, t[:45]) else re.sub(r"(?i)\d{1,4}|p.?mo", str(c.day), t, count=1)
            k = m[0].rfind("<Unicode>%s<" % t); return m[0][:k] + "<Unicode>%s<" % z + m[0][k + 10 + len(t):]
        x = re.sub(r"<TextLine.*?</TextLine>", f, x, flags=re.S); (R / ("inv" + v) / files[s - 1].name).write_text(x, encoding="utf-8")
    print("written")
