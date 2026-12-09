"""Volumes with the weekday as a heading in the middle and the day number in the margin (128 ...): dates from the weekday sequence, checked with the numbers.
Prints what does not fit. With "write" as last word the headings in data/01_raw_htr/invNNN become "Maandag 24=e d=o" (the originals are kept in data/01_raw_htr/invNNN_orig), so that split.sh can work as usual.
usage: wday.py 128 1717-10-24 18 192 [skip-from-scan-to-scan] [write]      (skip 35.6-46.4: from scan 35 right page y .2 to scan 46 left page y .8; a log kept on Deshima with weekdays of its own, 161)"""
import json, re, sys
from datetime import date, timedelta
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); R = Path("C:/NTH/dejima-dagregisters-pipeline")
v, d0, a, b = sys.argv[1], date.fromisoformat(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
WRITE = sys.argv[-1] == "write"; ORIG = R / "data/01_raw_htr" / ("inv%s_orig" % v); SRC = ORIG if ORIG.exists() else R / "data/01_raw_htr" / ("inv" + v)
skip = [tuple(map(float, x.split("-"))) for x in sys.argv[5:] if x != "write" and not x.startswith("shift=")]
SH = [tuple(map(date.fromisoformat, x[6:].split(":")[0].split(".."))) + (int(x.split(":")[1]) if ":" in x else 1,) for x in sys.argv[5:] if x.startswith("shift=")]  # shift=1778-03-09..1778-05-16: there the writer's weekday is one day behind (188)
kw = lambda k, x: next(((k + n) % 7 for a1, b1, n in SH if a1 <= x <= b1), k)  # shift=a..b:2 = two days behind (199, Claude 2026-12-05)
W = [r"maa?n|maen", r"d[iy][nj]{0,2}[gs]+s?d|ding", r"w{1,2}[oe]{1,2}n?s", r"don+d", r"v[rn][ijey]{1,3}d|vrijh", r"[sz]?a[tl]u{0,2}rd|[sz]ater", r"[sz]on+d"]  # [sz]: "Zaturdag" was never found (Claude 2026-12-05, 207); u{0,2}: "Satuurdag" (226)
H = re.compile(r"^\W{0,3}([A-Za-z]{2,7}?)")
def wd(t):
    t = re.sub(r"^\W+", "", t)
    if not re.match(r"(?i)\w{2,8}d(?:ag|=t|:t|h)|w{1,2}[oe]{1,2}n?sdag|vrijh=t$", t) or len(t) > 22: return None
    for i, w in enumerate(W):
        if re.match(r"(?i)(?:%s)\w{0,8}(?:[.\s=:,-]|$)" % w, t) and len(re.match(r"\w+", t)[0]) < 13: return i
NUM = re.compile(r"^\D{0,2}(\d{1,2})(?!\d)\s*[=:.„']*\s*(?:e|en|t|de|o)?\s*[.=:„'\s]*(?:[DdPpOL]|[A-Z][a-z]{2,8}|$)")
import os; QN = os.environ.get("WDAY_QNUM"); NX = float(os.environ.get("WDAY_NUMX", 0)); TN = os.environ.get("WDAY_TAILNUM")
INL = os.environ.get("WDAY_INLINE"); IL = re.compile(r"^\W{0,4}(?:den\s+)?(\d{1,2})\W{0,3}(?:e\W{0,2})?\s*([A-Za-z]{5,10})\W*(.*)$")  # WDAY_INLINE=1: "„ 15 Dingsdag text" on one line (209, Claude 2026-12-05)
WN = os.environ.get("WDAY_WDNUM"); IL2 = re.compile(r"^\W{0,3}([A-Za-z]{5,10})\W{0,6}(\d{1,2})(?!\d)\W*(.*)$")  # WDAY_WDNUM=1: "woensdag 23. text" on one line, weekday first (249, Claude 2026-12-06)
def inl(t):
    if WN:
        m = IL2.match(t)
        if m and wd(m[1]) is not None and 0 < int(m[2]) < 32: return (wd(m[1]), int(m[2]), m[3])
    m = INL and IL.match(t)
    return (wd(m[2]), int(m[1]), m[3]) if m and wd(m[2]) is not None and 0 < int(m[1]) < 32 else None  # WDAY_NUMX=.2: day numbers in a column up to x .2 of each page side count too (207, Claude 2026-12-05)
SX = float(os.environ.get("WDAY_SIDEX", .5))  # WDAY_SIDEX=.45: the right page's weekday column starts at x .50 (249, Claude 2026-12-06)
heads = []; V = []; VV = os.environ.get("WDAY_VERVOLG")
for s, f in enumerate(sorted(SRC.glob("*.xml")), 1):
    if not a <= s <= b or any(x <= s and s + 1 <= y for x, y in skip): continue
    x = f.read_text(encoding="utf-8"); w = int(re.search(r'imageWidth="(\d+)"', x)[1]); h = int(re.search(r'imageHeight="(\d+)"', x)[1]); L = []
    for m in re.finditer(r"<TextLine.*?</TextLine>", x, re.S):
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; u = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S)
        B = re.search(r'<Baseline points="([^"]+)"', m[0]); q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P
        L.append((sum(p[1] for p in q) / len(q) / h, min(p[0] for p in P) / w, u[-1].strip() if u else ""))
    for side in (0, 1):
        S = sorted(l for l in L if (l[1] >= SX) == bool(side))
        N = [(l[0], int(NUM.match(l[2])[1]), l[2]) for l in S if (l[1] < .13 or l[1] > .8 or NX and l[1] - side / 2 < NX) and l[0] > .07 and NUM.match(l[2]) and int(NUM.match(l[2])[1]) < 32]
        if TN: N += [(l[0], int(m[1]), l[2]) for l in S if l[1] - side / 2 < NX and l[0] > .07 and not NUM.match(l[2]) for m in [re.search(r"[a-zA-Z.\W]\s+(\d{1,2})\W{0,3}$", l[2])] if m and 0 < int(m[1]) < 32]  # WDAY_TAILNUM=1 (with WDAY_NUMX): day number at the end of a margin note, "Arriveerde de 6=de Jonk 16" (225, Claude 2026-12-05)
        if VV: V.extend((s, side, y, int(m[1])) for y, xx, t in S if y < .25 for m in [re.match(r"\W{0,3}[Vv]\w{3,9}\s*\w{0,4}\s*d\s?en\W{0,3}(\d{1,2})(?!\d)", t)] if m and 0 < int(m[1]) < 32)
        for y, xx, t in S:
            k = wd(t); il = None if k is not None and not (WN and inl(t) and inl(t)[2].strip(" .-—„")) else inl(t)
            if il and not any(a1 <= s + side / 2 + y / 2 <= b1 for a1, b1 in skip): heads.append([s, side, round(y, 3), t, il[0], il[1]]); continue  # skip holds for inline headings too (215, Claude 2026-12-05)
            if il: continue
            if k is None or y < .075 or any(a1 <= s + side / 2 + y / 2 <= b1 for a1, b1 in skip): continue
            n = sorted((abs(q[0] - y), q[1], q[2]) for q in N if abs(q[0] - y) < .05)
            z = sorted((q[0] - y, q[2]) for q in S if 0 < q[0] - y < .055 and len(q[2]) > 12); z = z and re.match(r"\D{0,2}(\d{1,2})\W{0,5}[a-zA-Z]", z[0][1])  # number at the start of the first line of text (149)
            if not z and QN: z = next((re.search(r"„\s*(\d{1,2})\s*\.?\s*„", q[2][:40]) for q in sorted(S) if 0 < q[0] - y < .055 and len(q[2]) > 12), None)  # WDAY_QNUM=1: "margin note „ 23 „ text" (216, Claude 2026-12-05)
            hn = re.search(r"\bd\s?en\W{0,3}(\d{1,2})(?!\d)", t) or WN and re.match(r"\W*[A-Za-z]{5,10}\W{0,6}(\d{1,2})(?!\d)", t)  # "Zondag den 16." (219, Claude 2026-12-05)
            heads.append([s, side, round(y, 3), t, k, int(hn[1]) if hn and 0 < int(hn[1]) < 32 else n[0][1] if n else int(z[1]) if z and 0 < int(z[1]) < 32 else None])
for vs, vside, vy, vn in V:  # WDAY_VERVOLG=1: "Vervolg van den 25" at the top of a page gives the number of the heading before it (217, Claude 2026-12-05)
    q = [h for h in heads if (h[0], h[1], h[2]) < (vs, vside, vy)]
    if q and q[-1][5] is None: q[-1][5] = vn
out, d = [], d0 - timedelta(1)
H2 = [h for i, h in enumerate(heads) if not (i + 1 < len(heads) and heads[i + 1][4] == h[4] and (heads[i + 1][0], heads[i + 1][1]) != (h[0], h[1]) and h[2] > .75)]  # without catchwords
nxt = lambda i: next((q for q in heads[i + 1:] if (q[0], q[1]) != (heads[i][0], heads[i][1])), None)
H2 = [h for h in H2 if not (h[2] > .9 and not inl(h[3]) and (lambda q: q and q[4] == h[4] and q[2] < .25)(nxt(heads.index(h))))]  # catchword below a later heading of the same page (209, Claude 2026-12-05)
# cheapest row of dates: a skipped day costs .12 (weeks more), a day number that does not fit costs 1 (one wrongly read number no longer derails the rest)
GAP = float(os.environ.get("WDAY_GAP", .12))  # WDAY_GAP=.03: a diary that skips weeks at a time (224, Claude 2026-12-05)
NWC = float(os.environ.get("WDAY_NUMWD", 1.5))  # WDAY_NUMWD=.2: a copy whose weekdays are often wrong while the day numbers are right: a wrong weekday under a fitting number costs little (235, Claude 2026-12-06)
best = {d: (0, None)}; T = []
JP = os.environ.get("WDAY_JUMP"); JP = JP and (float(JP.split("=")[0]), date.fromisoformat(JP.split("=")[1]))  # WDAY_JUMP=6.918=1830-06-04: the diary stops and starts again months later; the first heading from scan 6 right page y .836 on is that date (245, Claude 2026-12-06)
for s, side, y, t, k, n in H2:
    new = {}
    if JP and s + side / 2 + y / 2 >= JP[0]: q0 = min(best, key=lambda q: best[q][0]); new = {JP[1]: (best[q0][0], q0)}; JP = None; T.append(new); best = new; continue
    for q, (c, _) in best.items():
        for j in range(1, 29 if GAP >= .1 else 46):
            x = q + timedelta(j)
            k2 = kw(k, x)
            if x.weekday() != k2 and n not in (None, x.day): continue  # the writer put the wrong weekday: only when the number does not speak against it
            z = c + GAP * (j - 1) + ((3 if n is None else NWC if n == x.day else 1.5) if x.weekday() != k2 else 0 if n is None or n == x.day else 1)
            if x not in new or z < new[x][0]: new[x] = (z, q)
    T.append(new); m = min(v[0] for v in new.values()); best = {x: v for x, v in new.items() if v[0] < m + 6}
x = min(best, key=lambda q: best[q][0]); row = []
for new in reversed(T): row.append(x); x = new[x][1]
for (s, side, y, t, k, n), e in zip(H2, reversed(row)):
    flag = "!weekday" if e.weekday() != kw(k, e) else "" if n == e.day else "?" if n is None else "!%d" % n
    if (e - d).days > 1 or flag.startswith("!"): print(s, "LR"[side], y, t[:30], "n=", n, "->", e, "+%d" % (e - d).days, flag)
    out.append({"s": s, "side": side, "y": y, "t": t, "d": str(e), "n": n}); d = e
print(len(out), "headings", out[-1])
if WRITE:
    import shutil
    if not ORIG.exists(): shutil.copytree(R / "data/01_raw_htr" / ("inv" + v), ORIG)
    files = sorted(ORIG.glob("*.xml")); NAMES = "Maandag Dingsdag Woensdag Donderdag Vrijdag Saturdag Sondag".split(); good = {(o["s"], o["side"], o["y"]): o for o in out}
    for s in {h[0] for h in heads}:
        x = files[s - 1].read_text(encoding="utf-8"); w = int(re.search(r'imageWidth="(\d+)"', x)[1]); h = int(re.search(r'imageHeight="(\d+)"', x)[1])
        H = [q for q in heads if q[0] == s]
        def f(m):
            t = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = t[-1].strip() if t else ""
            P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; B = re.search(r'<Baseline points="([^"]+)"', m[0])
            q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P; y = sum(p[1] for p in q) / len(q) / h; xx = min(p[0] for p in P) / w; side = int(xx >= SX)
            for hd in H:
                if hd[1] == side and hd[3] == t and abs(hd[2] - y) < .001:
                    o = good.get((s, side, hd[2])); il = inl(t)
                    if o and il:
                        hl = "%s %d=e d=o" % (NAMES[date.fromisoformat(o["d"]).weekday()], int(o["d"][8:])); r = m[0].replace("<Unicode>%s" % t, "<Unicode>" + hl)
                        if not il[2].strip(): return r
                        r2 = re.sub(r'(<Baseline points=")([^"]+)', lambda b: b[1] + " ".join("%s,%d" % (p.split(",")[0], int(p.split(",")[1]) + 3) for p in b[2].split()), m[0].replace("<Unicode>%s" % t, "<Unicode>" + il[2].strip()))
                        if WN:  # the text half starts where its text starts, so the layout's column cut leaves it whole (249, Claude 2026-12-06)
                            x0 = min(p[0] for p in P); xc = int(x0 + (max(p[0] for p in P) - x0) * (len(t) - len(il[2].strip())) / max(len(t), 1))
                            r2 = re.sub(r'(<(?:Coords|Baseline) points=")([^"]+)', lambda b: b[1] + " ".join("%d,%s" % (max(int(p.split(",")[0]), xc), p.split(",")[1]) for p in b[2].split()), r2, count=2)
                        return r + re.sub(r'(<TextLine[^>]*id=")([^"]+)', r'\1\2b', r2, count=1)
                    return m[0].replace("<Unicode>%s" % t, "<Unicode>" + ("%s %d=e d=o" % (NAMES[date.fromisoformat(o["d"]).weekday()], int(o["d"][8:])) if o else "")) if o else ""
            if (xx < .13 or xx > .8) and y > .07 and re.fullmatch(r"\D{0,2}\d{1,2}\s*[=:.„'½/]*\s*\d?\s*(e|en|t|de|o)?\s*[.=:„'\s]*([DdPpfL]\W{0,3}\w{0,2}\W*|[A-Za-z]{3,9}\W*)?", t) and any(hd[1] == side and abs(hd[2] - y) < .04 for hd in H): return ""
            if (xx < .13 or xx > .8) and re.fullmatch(r"[DdLP]\W{0,3}[o0s]?\W*", t): return ""
            return m[0]
        x = re.sub(r"<TextLine.*?</TextLine>", f, x, flags=re.S)
        (R / "data/01_raw_htr" / ("inv" + v) / files[s - 1].name).write_text(x, encoding="utf-8")
    print("written")
