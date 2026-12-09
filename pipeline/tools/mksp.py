"""recut spec for a volume whose court journey is cut wrong and whose Deshima log sits inside it: every day is found again from the weekday headings.
usage: mksp.py 185 1775 MAINFROM MAINTO MAINSTART LOGFROM LOGTO LOGSTART [split]
  MAINFROM..MAINTO  raw entry dates (MM-DD) holding the journey; MAINSTART = day before the first journey day
  LOGFROM..LOGTO    raw entry dates holding the log; LOGSTART = day before the first log day
  split = MM-DD:k (or -)  then bracket groups, e.g. 03-10..03-13,03-15..03-19
  split = MM-DD:k   the log begins at text line k of that (journey) raw entry; lines before the first log heading go to the first log day
writes data/spNNN.txt (FROM..TO covers both), prints both day lists. Claude 2026-12-05 (from data/mksp184.py)"""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8"); R = "C:/NTH/dejima-dagregisters-pipeline/"
v, Y = sys.argv[1], sys.argv[2] + "-"; mf, mt, ms, lf, lt, ls = sys.argv[3:9]; sp = sys.argv[9] if len(sys.argv) > 9 and sys.argv[9] != "-" else None
D = [e for e in json.load(open(R + "data/inv%s_raw_cut.json" % v, encoding="utf-8")) if e["date"]]
src = {e["date"]: e for e in D}
WDN = [(r"ma[ae]n", 0), (r"din[gsd]|d[ae]ngs", 1), (r"w?w[oe]e?ns", 2), (r"donder|doen ?der", 3), (r"vre?[iy]j?", 4), (r"[zs]at[ue]r|zater", 5), (r"[sz]on", 6)]
WD = r"((?i:ma[ae]n|din[gsd]s?|d[ae]ngs|w?w[oe]e?ns|donder|doen ?der|vre?[iy]j?|[zs]at[ue]r|zater|[sz]on))(?i:dag?h?)\w{0,2}"
HEAD = re.compile(r"A\W{0,3}o\W{0,2}17\d{1,2}\b|[IJ]a\w{1,4}\s*(ten|de|sen|se)?\s*[Cc]ompt|^\W*Ten Comptoir|^\W*\w{0,2}an\s?g\w*\W*(A\W{0,3}o)?\W*(1\d\d\d)?\W*$|^\W*\d{0,4}\W*(Febru\w*|Maart|April|Meij|Junij|Iunij|Jun\w)\W*(1\d\d\d)?\W*$|^\W*(Febru\w*|Maart|April|Meij|Iunij)\s+[IJ]a\w+\W*$|^\W*\d{1,3}\W*$|^\W*1\d\d\d\W*$|^\W*C?opp\w{0,2}\W*$|^\W*\w{0,10}(dag|da)?\W*A\W{0,3}o\W*\d{0,4}\W*$")
def wdn(s):
    for p, n in WDN:
        if re.match(p, s, re.I): return n
def head(t):
    t = t.strip()
    m = re.match(WD + r"\.?\s*(\d{1,2})=e d=o$", t)
    if m: return wdn(m[1]), int(m[2]), ""
    m = re.match(WD + r"[.,)]?\s*(\d{1,2})\b\W{0,3}\s*(.*)", t)
    if m: return wdn(m[1]), int(m[2]), m[3]
    m = re.match(r"\W{0,2}(\d{1,2})\W{0,3}\s*\w?" + WD + r"[.,)\-]?(?:\s+(.*)|$)", t)
    if m: return wdn(m[2]), int(m[1]), m[3] or ""
    m = re.match(WD + r"[.,)]?\s+(?:Januar\w*|Februar\w*|Maart|April|Meij|Maij|Junij|Iunij|Julij|Augustus|September|October|November|December)\s+den\s+(\d{1,2})\W*\s*(.*)", t)
    if m: return wdn(m[1]), int(m[2]), m[3]
    m = re.match(WD + r"[.,)]?\s+(?!den\s+\d)(.+)", t)
    if m and t[0].isupper() or m and re.match(r"(?i)woensdagh", t): return wdn(m[1]), None, m[2]
    m = re.match(WD + r"[.,)]?$", t)
    if m and t[0].isupper(): return wdn(m[1]), None, ""
eq = []; import os; NUM = os.environ.get("MKSP_NUM") == "1"
def plan(H, d0):  # cheapest row of dates for (weekday, number) headings, costs as in wday.py (188)
    best = {d0: (0, None)}; T = []
    for w, n in H:
        new = {}
        for q, (c, _) in best.items():
            for j in range(1, 11):
                x = q + dt.timedelta(j); z = c + .5 * (j - 1) + (0 if x.weekday() == w else 1.5 if n else 3) + (0 if n is None or n == x.day else 1)
                if x not in new or z < new[x][0]: new[x] = (z, q)
        T.append(new); m = min(v[0] for v in new.values()); best = {x: v for x, v in new.items() if v[0] < m + 6}
    x = min(best, key=lambda q: best[q][0]); row = []
    for new in reversed(T): row.append(x); x = new[x][1]
    return row[::-1]
def days_of(ents, start, skip=lambda d, i: False, keep_margins=True, jump=True, loose=False, _col=None, _plan=None):
    dp = NUM and not jump  # MKSP_NUM=1: the log is dated by plan(), weekday and day number weighed together (188)
    if dp and _col is None and _plan is None:
        col = []; days_of(ents, start, skip, keep_margins, jump, loose, _col=col); _plan = plan(col, dt.date.fromisoformat(Y + start))
    days = []; cur = dt.date.fromisoformat(Y + start); pre = []; last = None; k = 0
    for e in ents:
        L = e["lines"]; d0 = e["date"][5:]
        for i, l in enumerate(L):
            if l["m"] or skip(e["date"], i): continue
            if HEAD.search(l["t"]): eq.append("= %s:%d" % (d0, i)); continue
            h = head(l["t"])
            if not h and loose:  # log: a weekday at the start of a line is a heading even in lower case (187)
                m = re.match(r"[\W\d]{0,14}" + WD + r"s?[.,)]?(?:\s+(?!den\b)(.*)|$)", l["t"].strip())
                if m: h = (wdn(m[1]), None, m[2] or "")
            if h and h[0] is not None:
                w, n, rest = h
                if days and ((last is not None and last[0] == w and (n is None or last[1] is None or last[1] == n or not days[-1][1])) if dp else (n == cur.day and w == cur.weekday())):  # the same day written twice (catchword, page number)
                    eq.append("= %s:%d %s" % (d0, i, rest) if rest else "= %s:%d" % (d0, i))
                    if rest: days[-1][1].append((e["date"], i, l["s"], False))
                    continue
                last = (w, n); c = cur + dt.timedelta(1)
                if dp:
                    if _col is not None: _col.append((w, n))
                    else: c = _plan[k]
                    k += 1
                else:
                    while c.weekday() != w: c += dt.timedelta(1)
                if n and c.day != n and jump:
                    k = next((c + dt.timedelta(7 * j) for j in range(1, 12) if (c + dt.timedelta(7 * j)).day == n), None)
                    if k: c = k
                    else: print("!! weekday/day mismatch", e["date"], i, l["t"])
                cur = c; days.append([c, pre]); pre = []
                eq.append("= %s:%d %s" % (d0, i, rest) if rest else "= %s:%d" % (d0, i))
                if not rest: continue
            (days[-1][1] if days else pre).append((e["date"], i, l["s"], False))
        if not keep_margins(e) if callable(keep_margins) else not keep_margins: continue
        for s in sorted({l["s"] for l in L if l["m"]}):
            M = [i for i, l in enumerate(L) if l["m"] and l["s"] == s]
            T = [(k, x) for k, dd in enumerate(days) for x in dd[1] if x[0] == e["date"] and x[2] == s]
            if not T: T = [(len(days) - 1, None)]
            for j, i in enumerate(M): days[T[min(len(T) - 1, j * len(T) // len(M))][0]][1].append((e["date"], i, s, True))
    return days
def rng(xs):
    out = []
    for d, i, *_ in sorted(xs):
        if out and out[-1][0] == d and out[-1][2] == i - 1: out[-1][2] = i
        else: out.append([d, i, i])
    return " ".join("%s:%d-%d" % (d[5:], a, b) for d, a, b in out)
sd, sk = (Y + sp.split(":")[0], int(sp.split(":")[1])) if sp else (None, None)
MAIN = [e for e in D if Y + mf <= e["date"] <= Y + mt]; LOG = [e for e in D if Y + lf <= e["date"] <= Y + lt]
if sd and src[sd] not in LOG: LOG = [src[sd]] + LOG
md = days_of(MAIN, ms, skip=lambda d, i: d == sd and i >= sk)
ld = days_of(LOG, ls, skip=lambda d, i: d == sd and i < sk, keep_margins=lambda e: e["date"] != sd, jump=False, loose=True)  # the log is kept day by day: no week jumps
for nm, dd in (("main", md), ("log", ld)):
    seen = set()
    for c, xs in dd:
        if c in seen: print("!! date twice", nm, c)
        seen.add(c)
def txt(xs): return [src[d]["lines"][i]["t"] for d, i, s, m in xs if not m]
G = [tuple(dt.date.fromisoformat(Y + x) for x in g.split("..")) for a_ in sys.argv[10:] for g in a_.split(",") if ".." in g]
def merge(dd):  # quiet days written as one sentence over several day headings -> one bracketed entry (ranges given after split)
    out = []
    for c, xs in dd:
        g = next((g for g in G if g[0] <= c <= g[1]), None)
        if g and out and out[-1][0] >= g[0] and out[-1][0] <= g[1]: out[-1] = [out[-1][0], c, out[-1][2] + xs]; continue
        out.append([c, c, xs])
    for o in out:
        g = next((g for g in G if g[0] <= o[0] <= g[1]), None)
        if g: o[0], o[1] = g  # a day heading lost in the transcription inside a group still belongs to it (187)
        if not txt(o[2]): print("!! no text", o[0], o[1])
    return out
md2 = []; st = None
for c, xs in md:  # a journey day heading with no text of its own shares the next day's text: "Vrijdag 4 / Saturdag 5 ..." -> 04-04..04-05 (187)
    if not xs: st = st or c; continue
    md2.append([st or c, c, xs]); st = None
md = md2; ld = merge(ld)  # groups are for the log only
f = lambda a, b: str(a)[5:] + ("" if a == b else ".." + str(b)[5:])
a = min(e["date"] for e in MAIN + LOG); b = max(e["date"] for e in MAIN + LOG)
S = ["FROM %s TO %s" % (a, b)] + ["%s %s" % (f(c, e2), rng(xs)) for c, e2, xs in md] + ["L %s %s" % (f(c, e2), rng(xs)) for c, e2, xs in ld]
eq = list(dict.fromkeys(eq))
open(R + "data/sp%s.txt" % v, "w", encoding="utf-8").write("\n".join(S + eq) + "\n")
for nm, dd in (("MAIN", md), ("LOG", ld)):
    print("====", nm)
    for c, e2, xs in dd:
        print(f(c, e2), c.strftime("%a"), len(xs), "|", " / ".join(txt(xs)[:3])[:110])
