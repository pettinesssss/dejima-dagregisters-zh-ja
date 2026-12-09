"""Volumes of the 1840s-50s (1613 ...): the date stands alone in a column left of the text ("25 Julij 1843", "26", "1 Augustus", "3. d„o",
"4 - 10. d„o."), no weekday; the text of a day starts at the height of its date.  Claude 2026-12-06
Each page half (spreads split at x .5; scans narrower than 3000 px are one page) is read top down; a date line (left of DCOL_X of its
page half, default .3) opens a day, every other line goes to the day opened last (a date sorts DCOL_TOL above its own height, default .015,
so the text line at its height follows it). The month and year come from the date when written, else they run on; a lower day number
without a month is the next month. Days with no text are left out (printed). "4 - 10" gives one day dated 4 and a gr row "4 | 10 |".
Writes data/02_parsed_entries/invNNN.json (headings "Maandag 4=e d=o", as split.sh makes them) with "write"; prints jumps of over 10 days.
usage: dcol.py 1613 2 14 1843-07-18 [skip 5-6,9,25R] [write]     (first scan, last scan, the day before the first date)
DCOL_OLD=1 (vols 53-54, 1630s; Claude 2026-12-06): days written "Adij 6=en d=o ...", "P=mo d=o", "9: 10 en 11=en d„o" at the text margin; the
month comes from the running head ("September ao. 1633") or a month written in the text ("Januarius 1638 Adij P=mo"), "@ s L .y 1638-06"
in dcolNNN.txt where none is written. Of all date lines the longest chain going forward is kept (each day in its head's month or the next);
a day number that lost a digit ("7" for "17") is read as the one number between its neighbours; the rest stays text ("?? not a date").
DCOL_DROP=25L>.19,134R<.13 leaves out part of a page half; DCOL_ORDER=3L,2,3R,4-134 reads the scans in that order (a leaf bound wrongly)."""
import datetime as dt, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8"); R = "C:/NTH/dejima-dagregisters-pipeline/data/"
v, a, b, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), dt.date.fromisoformat(sys.argv[4]); WRITE = sys.argv[-1] == "write"
SK = set(); SKS = set()
RANK = {}  # DCOL_ORDER=3,2,4-134: the scans in this order (a leaf bound in the wrong place); first/last scan are then ignored
for z in os.environ.get("DCOL_ORDER", "").split(","):
    if z[-1:] in ("L", "R"): RANK.setdefault((int(z[:-1]), "LR".index(z[-1])), len(RANK)); RANK.setdefault(int(z[:-1]), len(RANK) - 1)  # one page half: "3L,2,3R"
    elif z: q_ = list(map(int, z.split("-"))); [RANK.setdefault(k, len(RANK)) for k in range(q_[0], q_[-1] + 1)]
DROP = [(int(m[1]), "LR".index(m[2]), m[3], float(m[4])) for m in [re.match(r"(\d+)([LR])([<>])([.\d]+)", z) for z in os.environ.get("DCOL_DROP", "").split(",") if z]]
for x in sys.argv[5:]:
    if x.startswith("skip"): continue
    for q in x.split(","):
        if re.fullmatch(r"\d+(-\d+)?", q): p = list(map(int, q.split("-"))); SK |= set(range(p[0], p[-1] + 1))
        elif re.fullmatch(r"\d+[LR]", q): SKS.add((int(q[:-1]), "LR".index(q[-1])))  # one page half: "skip 25R"
WDPRE = os.environ.get("DCOL_WDPRE"); LOOSE = os.environ.get("DCOL_LOOSE"); UNITS = set("stx stucx stucks stuck st p ps pees peeckel pecul picol cattij cattijs catt cat taijl taijlen tail thail thaijl mas ma mijl mijlen vadem vademen uijr uijren uren ure dagen daghen maenden jaren jaer kisten kist balen baal packen pack persoonen man mannen schepen joncken jonck ganten gant lb pont ponden realen r rijx sturs stars siturs stuxs stux tattij w ser sex sir coper eijgers talegia pr pp pt castij kimptouans".split())  # words after a number that make it a count, not a day (DCOL_LOOSE)
HX = float(os.environ.get("DCOL_X", .3)); TOL = float(os.environ.get("DCOL_TOL", .015)); INL = os.environ.get("DCOL_INLINE"); AUTO = float(os.environ.get("DCOL_AUTO", 0)); SEQ = int(os.environ.get("DCOL_SEQ", 0)); REP = os.environ.get("DCOL_REPEAT"); OLD = os.environ.get("DCOL_OLD")
MON = [(r"jan|iann?u", 1), (r"feb", 2), (r"m[ae]+a?r[tc]", 3), (r"ap+r", 4), (r"m[ae]+[ijy]", 5), (r"[ji]un", 6), (r"[ji]ul", 7), (r"aug|oug", 8), (r"sep", 9), (r"o[ck]?t", 10), (r"nov", 11), (r"d[eo]c", 12)]
DT = re.compile(r"^\W{0,3}(\d{1,2})(?!\d)(?:\s*(?:e|en|ste|de)\b)?((?:\W{0,4}(?:tot|t/m|en|a|&amp;|&|-|—|–)?\W{0,3}\d{1,3}(?!\d)){0,14})\W{0,4}([A-Za-z]{3,10}\b)?\W{0,4}(1[6-9]\d\d\d?)?\W{0,4}(?:[dD]\W{0,3}o\b\W*|„\W*)?(.*)$")  # "5, 6, 7. 8 en 9 November 1843" = 5 .. 9
NAMES = "Maandag Dingsdag Woensdag Donderdag Vrijdag Saturdag Sondag".split()
import difflib
MN = {"januarius": 1, "januarij": 1, "februarius": 2, "februarij": 2, "maert": 3, "martij": 3, "aprill": 4, "april": 4, "meij": 5, "maij": 5, "junij": 6, "junius": 6, "julius": 7, "julij": 7, "augustus": 8, "september": 9, "october": 10, "november": 11, "december": 12}
def fmon(w):  # a running head as the HTR read it ("Ngeert", "Veert", "Pril", "Nevember"): the nearest month name
    w = w.lower(); r = max(MN, key=lambda k: difflib.SequenceMatcher(None, w, k).ratio() + .1 * (w[-3:] == k[-3:]))
    return MN[r] if difflib.SequenceMatcher(None, w, r).ratio() >= .55 else mon(w)
def mon(w): return next((m for rx, m in MON if re.match(rx, w, re.I)), None) if w else None
L = []
for f in sorted(glob.glob(R + "01_raw_htr/inv%s/*.xml" % v)):
    s = int(f[-8:-4])
    if (s not in RANK if RANK else s < a or s > b) or s in SK: continue
    x = open(f, encoding="utf-8").read(); W = int(re.search(r'imageWidth="(\d+)"', x)[1]); H = int(re.search(r'imageHeight="(\d+)"', x)[1])
    RL = []
    for m in re.finditer(r"<TextLine\b.*?</TextLine>", x, re.S):
        t = re.findall(r"<Unicode>(.*?)</Unicode>", m[0], re.S); t = (t[-1] if t else "").strip()
        if not t: continue
        P = [tuple(map(int, p.split(","))) for p in re.search(r'<Coords points="([^"]+)"', m[0])[1].split()]; B = re.search(r'<Baseline points="([^"]+)"', m[0])
        q = [tuple(map(int, p.split(","))) for p in B[1].split()] if B else P; y = sum(p[1] for p in q) / len(q) / H; x0 = min(p[0] for p in P) / W
        side = 0 if W < 3000 else int((x0 + max(p[0] for p in P) / W) / 2 >= .5); sx = x0 if W < 3000 else (x0 - .5 * side) / .5
        if (s, side) not in SKS and not any(s == q[0] and side == q[1] and (y > q[3] if q[2] == ">" else y < q[3]) for q in DROP): RL.append([t, y, x0, side, sx])
    if AUTO:  # DCOL_AUTO=.02 (1616): the date column limit is each page half's median line start less AUTO, not a fixed DCOL_X
        for sd in (0, 1):
            X = sorted(r[4] for r in RL if r[3] == sd)
            if X:
                k = X[len(X) // 2] - AUTO - HX
                for r in RL:
                    if r[3] == sd: r[4] -= k
    RL.sort(key=lambda r: (r[3], r[4] >= HX, r[1], r[2])); M2 = []
    for r in RL:  # one date line the HTR cut in pieces ("14, 15, 16" / "13," / "12,1" at one height, 1614): joined left to right
        p = M2[-1] if M2 else None
        if p and r[4] < HX and p[4] < HX and p[3] == r[3] and abs(p[1] - r[1]) < .009 and re.search(r"\d", r[0]) and re.match(r"\W{0,3}\d", p[0] if p[2] <= r[2] else r[0]):
            p[0] = (p[0] + " " + r[0]) if p[2] <= r[2] else (r[0] + " " + p[0]); p[2] = min(p[2], r[2]); p[4] = min(p[4], r[4]); continue
        M2.append(r)
    for t, y, x0, side, sx in M2:
        if (y < .07 or y > .95) and re.fullmatch(r"\W*\d{1,4}\W*|\W*1[56]\d\d\W*\d{0,3}\W*", t): continue  # archive stamp, page number
        if INL and sx < HX: t = re.sub(r"^\W{0,3}([A-Za-z]{3,10})\.?\s+(\d{1,2})(?!\d)", lambda q: q[2] + " " + q[1] if mon(q[1]) else q[0], t)  # "November 3 Ofschoon ..." (1616): month first
        if OLD and y < .09 and re.search(r"(?i)\b(a\W{0,2}o|anno|1[67]\d\d)\W*$", t) and re.search(r"(?i)[a-z]{3}", t) and not re.search(r"(?i)\bd\W{0,3}o\b", t):  # running head "September ao. 1633": the month (and year) of the page
            w = re.search(r"(?i)[a-z]{3,12}", t); yy = re.search(r"1[67]\d\d", t); mm = fmon(w[0]) if w else None
            if mm: L.append(dict(s=s, side=side, y=y - .05, t=t, hd=False, g=None, m=False, c=None, rh=(int(yy[0]) if yy else None, mm)))
            continue
        if OLD:  # a month written in the text ("Januarius 1638 Adij P=mo ...", vol 54 has no running heads): a page head for what follows
            q_ = re.match(r"^\W{0,3}([A-Za-z]{3,12})\W{0,3}(?:(?:a\W{0,2}o|anno)\W{0,3})?(1[67]\d\d)?\W*(.*)$", t); w_ = q_ and q_[1].lower()
            if q_ and (len(w_) >= 5 and max(difflib.SequenceMatcher(None, w_, k_).ratio() for k_ in MN) >= .8 or len(w_) <= 4 and mon(w_)) and (q_[2] or not q_[3] or re.fullmatch(r"(?i)[a-z]{1,2}\W?d?\W?[iyo]{1,2}[ij]?\W*", q_[3]) or re.match(r"(?i)(?:[a-z]{1,2}\W?d?\W?[iyo]{1,2}[ij]?\W*)?(?:\d{1,2}\b|p\W{0,2}r?\W{0,2}(?:i?mo|m|o)\b)", q_[3])):
                L.append(dict(s=s, side=side, y=y - TOL - .001, t=t, hd=False, g=None, m=False, c=None, rh=(int(q_[2]) if q_[2] else None, fmon(q_[1]))))
                if not q_[3] or re.fullmatch(r"(?i)[a-z]{1,2}\W?d?\W?[iyo]{1,2}[ij]?\W*", q_[3]): continue  # "Maert Adij" over the first date
                t = q_[3]
        t0 = t; OKD = False
        if OLD:  # DCOL_OLD=1 (53, 1630s): "Adij 6= d=o tegens ...", "P=mo d=o", "9=en en 10=en d„o ..." at the text margin; "d=o" marks the date
            t = re.sub(r"(?i)\bdi\W?tt?o\b", "d=o", t)
            if WDPRE: t = re.sub(r"(?i)^\W{0,3}[a-z]{3,10}\W{0,3}\s*(?=\d{1,2}\W{0,3}(?:e|en|ste|de)?\W{0,4}d\W{0,3}o\b)", "", t)  # DCOL_WDPRE=1 (67, Happart): "Martis 11e. ditto", "Jovis, 20:e ditto.": the Latin weekday (read any way) before the day goes
            t = re.sub(r"(?i)^\W{0,3}(?:[a-z]{1,2}\W?d?\W?[iyo]{1,2}[ij]?|ady|dij|d[ce]n)\W*(?=\d|p\W{0,2}r?\W{0,2}(?:i?mo|m)\b)", "", t)
            t = re.sub(r"(?i)^\W{0,3}p\W{0,2}r?\W{0,2}(?:i?mo|m)\b", "1", t); t = re.sub(r"(?i)(?<=\d)\s{0,2}[=„:.,']{0,3}\s{0,2}(?:en|e|n|r|ste|de|s)?\b(?=\W{0,4}(?:ende?\b|en\b|a\b|tot\b|&amp;|&|d\W{0,3}o\b|\d))", " ", t)
            t = re.sub(r"(?i)\bende\b", "en", t)
            if re.match(r"(?i)^\W{0,3}\d{1,2}(?:\W{0,4}(?:en|a|tot|&amp;|&)?\W{0,3}\d{1,2})*\W{0,4}d\W{0,3}o\b", t): OKD = True
            elif LOOSE and (ql_ := re.match(r"(?i)^(\W{0,3}\d{1,2}(?:[.:]?\s{0,2}(?:en\s+)?\d{1,2})*)(?:[=:]?e[n:]?\b)?[.:]?\s+([a-z'’]+)", t)) and ql_[2].lower() not in UNITS:
                t = re.sub(r"[.:]", " ", ql_[1]) + " d=o " + t[ql_.end(1):].lstrip(" .:"); OKD = True  # DCOL_LOOSE=1 (59, Overtwater 1644-45): "25. Met den dagh ...", "den 19. compt alhier ...": no "d=o" after the day
            else: t = t0
        g = DT.match(t); n = g and 0 < int(g[1]) < 32 and (not g[3] or mon(g[3]) or g[3].lower() in ("en", "id", "idem"))
        hd = bool(n and sx < HX and (not g[5].strip(" .-—„") or INL or OLD and OKD or re.fullmatch(r"(?i)\W*(e|en)?\W*(id|idem)?\W*(id\W*)?", g[5]) or g[3] and g[3].lower() in ("en", "id", "idem")))
        if sx < HX and re.fullmatch(r"\W*(?:[„\"]|i?d|d\W{0,2}o|id\W+id)\W*", t, re.I): continue  # ditto mark under or beside a date ("d„" read as "id")
        cq = SEQ and not hd and sx < HX + AUTO + .015 and re.match(r"^\W{0,3}(\d{1,2})(?!\d)\.?(?:\s+[A-Z]|\s*$)", t)
        L.append(dict(s=s, side=side, y=y - (TOL if hd else 0), t=t, hd=hd, g=g if hd else None, m=not hd and sx < HX and not OLD, c=cq and int(cq[1])))
FX = R + "dcol%s.txt" % v  # by hand, from the page images: "+ 5 L .478 30" adds a date line there, "- 11 L .911 23" drops the line starting so near that height
if os.path.exists(FX):
    near = lambda s, side, y: " || ".join(repr(l["t"][:40]) for l in L if l["s"] == s and l["side"] == side and abs(l["y"] + (TOL if l["hd"] else 0) - y) < .02)  # what the lines there read as, to write the fix with
    def fnd(s, side, y, t):  # the line starting with t near height y (a date line sorts TOL higher; a day number at the text margin, DCOL_SEQ, may be given either way)
        c = [(min([abs(l["y"] + (TOL if l["hd"] else 0) - y)] + ([abs(l["y"] + TOL - y)] if not l["hd"] else [])), i) for i, l in enumerate(L) if l["s"] == s and l["side"] == side and l["t"].startswith(t)]
        c = [q for q in c if q[0] < .012]; return min(c)[1] if c else None
    RR = open(FX, encoding="utf-8").read().split(chr(10)); RR = [r for r in RR if r[:1] == "+"] + [r for r in RR if r[:1] != "+"]  # added dates first, so ! ^ - can point at them
    for r in RR:
        q = re.match(r"([+^!=~*@-]) (\d+) ([LR]) ([.\d]+) (.*)", r)
        if not q: continue
        s, side, y, t = int(q[2]), "LR".index(q[3]), float(q[4]), q[5].strip()
        if q[1] == "@":  # "@ 292 L .30 1638-06": from here on the month is June 1638 (DCOL_OLD; a month the diary does not write)
            L.append(dict(s=s, side=side, y=y, t="", hd=False, g=None, m=False, c=None, rh=(int(t[:4]), int(t[5:7])))); continue
        if q[1] == "!":  # "! 22 R .730 18": a date with nothing written after it (a dash): no entry, the brace rule leaves it alone
            k = fnd(s, side, y, t); hit = L[k] if k is not None else None
            if not hit: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            hit["alone"] = True; continue
        if q[1] == "=":  # "= 5 R .875 17": this date opens its own entry even if the days above it have no text (their ditto marks were not read)
            k = fnd(s, side, y, t); hit = L[k] if k is not None else None
            if not hit: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            hit["new"] = True; continue
        if q[1] == "^":  # "^ 4 R .767 18": this date still belongs to the brace above it (its text stands higher up)
            k = fnd(s, side, y, t); hit = L[k] if k is not None else None
            if not hit: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            hit["back"] = True; continue
        if q[1] == "~":  # "~ 18 L .643 13 18": the day number at the start of that line was misread (13 for 18), or was not taken for a date ("~ 12 L .802 19 19"): the text stays
            o, nw = t.split(None, 1); lit = "_" in o; o = o.replace("_", " "); k = fnd(s, side, y, o)
            if k is None: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            l = L[k]; l["t"] = nw.replace("_", " ") + l["t"][len(o):] if lit else re.sub(r"^\W*\d{1,2}", nw, l["t"]);  # "~ 13 L .467 10:_en_21 10:_en_11": a literal start of the line (_ = space) replaced l["c"] = int(re.match(r"d+", nw)[0]) if l.get("c") else l.get("c")
            l["hd"] = True; l["m"] = False; g = DT.match(l["t"]); l["g"] = g if not g[3] or mon(g[3]) or g[3].lower() in ("en", "id", "idem") else re.match(r"^\W*(\d{1,2})(?!\d)()()()\W{0,3}(.*)$", l["t"])
            continue
        if q[1] == "*":  # "* 10 L .23 27": that line is text, not a date ("27 October 1847, namens ...")
            k = fnd(s, side, y, t)
            if k is None: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            l = L[k]; l["y"] += TOL if l["hd"] else 0; l["hd"] = False; l["g"] = None; l["m"] = False; l["c"] = None; continue
        if q[1] == "-":
            k = fnd(s, side, y, t)
            if k is None: print("NOT FOUND:", r, "| near:", near(s, side, y)); continue
            L.pop(k); continue
        g = DT.match(t); g = g if not g or not g[3] or mon(g[3]) or g[3].lower() in ("en", "id", "idem") else re.match(r"^\W*(\d{1,2})(?!\d)()()()\W{0,3}(.*)$", t)
        L = [l for l in L if not ((l["m"] or l["hd"]) and l["s"] == s and l["side"] == side and abs(l["y"] + (TOL if l["hd"] else 0) - y) < .012)]  # what the HTR made of that date goes
        L.append(dict(s=s, side=side, y=y - TOL, t=t, hd=True, g=g, m=False, yr=True))
seen = set(); L2 = []
for l in L:  # the HTR sometimes gives one line twice
    k = (l["s"], l["side"], round(l["y"] * 200), l["t"])
    if k not in seen: seen.add(k); L2.append(l)
L = L2
L.sort(key=lambda l: (RANK.get((l["s"], l["side"]), RANK.get(l["s"], l["s"])), l["side"], l["y"]))
if OLD:  # DCOL_OLD: of all the date lines take the longest chain going forward, each day in the month of its page head or the next; the rest is text
    C = []; yy = d.year; pm = (d.year, d.month)
    for i, l in enumerate(L):
        if l.get("rh"):
            Y0, M0 = l["rh"]; yy = Y0 if Y0 and abs(Y0 - yy) <= 1 else (yy + 1 if M0 < pm[1] - 6 else yy); pm = (yy, M0); continue
        if not l["hd"] or l.get("alone"): continue
        g = l["g"]; n = int(g[1]); ns = [int(q) for q in re.findall(r"\d+", g[2] or "")]; last = ns[-1] if ns else None
        for k in ((0, 1, 2, 3) if not mon(g[3]) else (None,)):  # the page head month, or the next (costs a little, more for a high day number); two or three on only where no head was written (one month at a time, below)
            if k is None: mq = mon(g[3]); yq = pm[0] + (1 if mq < pm[1] - 6 else -1 if mq > pm[1] + 6 else 0)
            else: yq, mq = pm[0] + (pm[1] + k - 1) // 12, (pm[1] + k - 1) % 12 + 1
            try: q = dt.date(yq, mq, n)
            except ValueError: continue
            q2 = next((q + dt.timedelta(j) for j in range(1, 40) if (q + dt.timedelta(j)).day == last), q) if last and last > n and last - n < 32 else q
            C.append((i, q, q2, .1 if k == 1 and n <= 12 else .4 if k == 1 else .5 if k else 0))
    if C:
        mi = lambda q: q.year * 12 + q.month
        best = [1 - C[x][3] - min(.9, .0005 * (C[x][1] - d).days ** 2) if mi(C[x][1]) <= mi(d) + 1 or C[x][3] == 0 else -9 for x in range(len(C))]; prv = [-1] * len(C)  # more days first; of equal chains the one with the smaller gaps
        for x in range(len(C)):
            if C[x][1] <= d: best[x] = -9; continue
            for y_ in range(x):
                if C[y_][0] < C[x][0] and C[y_][2] < C[x][1] and best[y_] > 0 and (mi(C[x][1]) <= mi(C[y_][2]) + 1 or C[x][3] == 0):
                    v_ = best[y_] + 1 - C[x][3] - min(.9, .0005 * (C[x][1] - C[y_][2]).days ** 2)
                    if v_ > best[x]: best[x] = v_; prv[x] = y_
        x = max(range(len(C)), key=lambda q: best[q]); keep = {}
        while x >= 0: keep[C[x][0]] = C[x][1]; x = prv[x]
        KI = sorted(keep)
        for i, l in enumerate(L):
            if l["hd"] and not l.get("alone") and not l.get("rh") and i not in keep:  # a day number that lost or gained a digit ("Ady 17" read "7"): the one reading between its neighbours
                lo = max([keep[j] for j in keep if j < i] or [d]); hi = min([keep[j] for j in keep if j > i] or [lo + dt.timedelta(45)]); n = int(l["g"][1]); c = set()
                for m_ in {n + 10, n + 20, n - 10, n - 20, n % 10 + 10, n % 10 + 20, n % 10}:
                    for b_ in (lo, hi):
                        try: q = dt.date(b_.year, b_.month, m_)
                        except ValueError: continue
                        if lo < q < hi: c.add(q)
                if len(c) == 1: keep[i] = c.pop(); print("?? day number read as", keep[i], l["s"], "LR"[l["side"]], round(l["y"] + TOL, 3), l["t"][:40])
        for i, l in enumerate(L):
            if l["hd"] and not l.get("alone") and not l.get("rh"):
                if i in keep: l["fd"] = keep[i]
                else: print("?? not a date (text)", l["s"], "LR"[l["side"]], round(l["y"] + TOL, 3), l["t"][:40]); l.update(hd=False, m=False, g=None, y=l["y"] + TOL)
PM = CM = None; E = []; title = []; cur = None; yr = d.year; empty = []; d0 = d; pg = None
for l in L:
    top = (l["s"], l["side"]) != pg; pg = (l["s"], l["side"])
    if REP and top and l["hd"] and cur is not None and (int(l["g"][1]) == d.day and (not mon(l["g"][3]) or mon(l["g"][3]) == d.month) or mon(l["g"][3]) == d.month and 0 < d.day - int(l["g"][1]) < 8):  # (or misread a little lower, with the month)  # DCOL_REPEAT=1 (1617): the day running on is written again at the top of the page
        l = dict(l, hd=False, m=False, t=l["g"][5] or ""); l["g"] = None
        if l["t"]: cur["L"].append(l)
        continue
    if l.get("rh"):  # DCOL_OLD: running head month
        Y0, M0 = l["rh"]; PM = (Y0 if Y0 and abs(Y0 - d.year) <= 1 else (d.year + 1 if M0 < d.month - 6 else d.year), M0); CM = PM; continue
    if SEQ and not l["hd"] and l.get("c") and cur is not None:  # DCOL_SEQ=4 (1616): a line at the text margin opening with the day number of one of the next SEQ days opens that day
        if any((d + dt.timedelta(k)).day == l["c"] for k in range(1, SEQ + 1)): l["hd"] = True; g = DT.match(re.sub(r"^\W*", "", l["t"])); l["g"] = g if not g[3] or mon(g[3]) else re.match(r"^\W*(\d{1,2})(?!\d)()()()\W{0,3}(.*)$", l["t"])  # "13 Niets ...": "Niets" is no month
    if not l["hd"]:
        if cur is None: (E[-1]["L"] if E else title).append(l)
        else: cur["L"].append(l)
        continue
    g = l["g"]; n = int(g[1]); M = mon(g[3]); Y = int(g[4]) if g[4] and (abs(int(g[4][:4]) - yr) <= 1 or l.get("yr")) and len(g[4]) == 4 else None  # a year written by hand in dcolNNN.txt holds even far off
    ns = [int(q) for q in re.findall(r"\d+", g[2] or "")]; last = ns[-1] if ns else None  # a list of days: the last number ends it (a misread one in between does not matter)
    if Y: yr = Y
    if M:
        ml = lambda y: [31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][M - 1]
        e = None if n > ml(yr) else dt.date(yr, M, n)
        if e and not Y and e < d - dt.timedelta(40): e = dt.date(yr + 1, M, n) if n <= ml(yr + 1) else None  # month without a year: the nearest one ahead
        elif e and not Y and e > d + dt.timedelta(250): e = dt.date(yr - 1, M, n) if n <= ml(yr - 1) else None
        if e and M and not Y and e < d - dt.timedelta(20) and last and last < n: e = None
    else:
        e = next((d + dt.timedelta(k) for k in range(1, 62) if (d + dt.timedelta(k)).day == n), None)
        if l.get("fd"): e = l["fd"]
        elif PM:  # DCOL_OLD: the day counts in the month of the page head (or the month after, when the number drops); so missed days do not shift the rest
            e = None
            for k in (0, 1):
                yq, mq = CM[0] + (CM[1] + k - 1) // 12, (CM[1] + k - 1) % 12 + 1
                try: q = dt.date(yq, mq, n)
                except ValueError: continue
                if q > d and (k == 0 or (d.year, d.month) < (yq, mq) and (d.day >= 15 and n <= 12 or (d.year, d.month) < CM)): e = q; break  # into the next month only near a month end
            if e and (e - d).days > 45: e = None
            if e is None:
                print("?? not a date (text)", l["s"], "LR"[l["side"]], round(l["y"], 3), l["t"][:40], "| day", d)
                if cur is not None: cur["L"].append(dict(l, hd=False, m=False, t=l["t"], g=None))
                continue
            CM = (e.year, e.month)
    if l.get("fd"): e = l["fd"]
    if e is None: print("?? no date", l["s"], "LR"[l["side"]], round(l["y"], 3), l["t"][:40]); continue
    if os.environ.get("DCOL_V"): print(" ", l["s"], "LR"[l["side"]], round(l["y"] + TOL, 3), l["t"][:30], "->", e)
    if os.environ.get("DCOL_GAP") and (e - d).days > 1 and not (cur and not any(not q["m"] for q in cur["L"])): print("gap", l["s"], "LR"[l["side"]], round(l["y"] + TOL, 3), d, "->", e, *(["|"] + ["%.3f:%s" % (q["y"], q["t"][:14]) for q in cur["L"] if re.match(r"\W{0,3}(\d{1,2}\b|[A-Z][a-z]{2,9}\.? \d)", q["t"])][:6] if cur else []))
    if (e - d).days > 10 or e <= d: print("jump", l["s"], "LR"[l["side"]], round(l["y"], 3), l["t"][:40], "->", e, "%+d" % (e - d).days)
    e2 = next((e + dt.timedelta(k) for k in range(1, 40) if (e + dt.timedelta(k)).day == last), None) if last and last > n and last - n < 32 else None
    if l.get("alone"):
        if cur and not any(not q["m"] for q in cur["L"]): empty.append(cur["d"]); E.remove(cur)
        cur = None; d = e2 or e; yr = d.year; empty.append(e); continue
    if cur and not l.get("new") and (l.get("back") or not any(not q["m"] for q in cur["L"])) and (e - (cur.get("end") or cur["d"])).days < 15:  # dates stacked over one text (a brace, or dots): one entry
        cur["end"] = e2 or e; d = cur["end"]; yr = d.year
    else:
        if cur and not any(not q["m"] for q in cur["L"]): empty.append(cur["d"]); E.remove(cur)
        cur = dict(d=e, s=l["s"], L=[], h=l); E.append(cur); d = e; yr = e.year
        if e2: cur["end"] = e2; d = e2
    if g[5].strip(" .-—„") and not re.fullmatch(r"(?i)\W*(en|1[89]\d+)\W*", g[5]): cur["L"].append(dict(l, t=g[5].strip(), hd=False, m=False))
if cur and not any(not q["m"] for q in cur["L"]): empty.append(cur["d"]); E.remove(cur)
print(len(E), "days", E[0]["d"], "..", E[-1]["d"], "| left out, no text:", " ".join(str(x)[5:] for x in empty))
GR = ["%s | %s |" % (e["d"], e["end"]) for e in E if e.get("end")]
for r in GR: print("gr:", r)
ds = [e["d"] for e in E]; dup = sorted({x for x in ds if ds.count(x) > 1}); print("double:", dup) if dup else None
if WRITE:
    URL = "https://www.nationaalarchief.nl/onderzoeken/archief/1.04.21/invnr/%s/file/NL-HaNA_1.04.21_%s_%04d"; out = []; k = {}
    def eid(s): k[s] = k.get(s, 0) + 1; return "inv%s_s%04d_%02d" % (v, s, k[s])
    if title and not re.search(r"(?i)register|journaal|aanteekening|aanteekenin", " ".join(l["t"] for l in title[:8])):  # the end of the day before the first date
        E.insert(0, dict(d=d0, s=title[0]["s"], L=title, h=title[0])); title = []
    if title: out.append(dict(entry_id=eid(title[0]["s"]), type="title", scan_start=title[0]["s"], scan_end=title[-1]["s"], date=None, date_conf="high", image_url=URL % (v, v, title[0]["s"]), lines=[dict(t=l["t"], m=l["m"], s=l["s"]) for l in title]))
    for e in E:
        S = [e["s"]] + [l["s"] for l in e["L"]]
        out.append(dict(entry_id=eid(e["s"]), type="day", scan_start=min(S), scan_end=max(S), date=str(e["d"]), date_conf="high", image_url=URL % (v, v, e["s"]),
                        lines=[dict(t="%s %d=e d=o" % (NAMES[e["d"].weekday()], e["d"].day), m=False, s=e["s"])] + [dict(t=l["t"], m=l["m"], s=l["s"]) for l in e["L"]]))
    json.dump(out, open(R + "02_parsed_entries/inv%s.json" % v, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("written", len(out))
