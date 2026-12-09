"""PageXML -> diary entries with calendar-checked dates -> data/02_parsed_entries/inv068.json
usage: python ingest.py 068 1654-10-31 1655-10-23 2 70 "Specificatie der goederen"
       (inventory, first day, last day, first scan, scan where the goods list starts, regex of its title)
       add --geom when the pages have tidy running heads (month, place) above the text
       add --margins when a later hand wrote many notes in the margin: they are kept behind the text of their day
       add --lead when several quiet days are counted in front of the weekday ("5. 6. 7. 8. en Dingsdag den 9. d:o")
       add --dito when the diary gives only day numbers ("11. dito"): outdented lines are the anchors, the running head checks the month
Dates come from this script: weekday + day number must fit the real calendar; the model does not set them."""
import os, re, sys, json, datetime as dt
from difflib import SequenceMatcher
from pathlib import Path
import layout
from layout import ordered, ANCHOR, MONTHS, norm_date
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
inv, d0, d1, first, list_scan, list_rx = sys.argv[1:7]
DITO = "--dito" in sys.argv
OV = json.loads((ROOT / "config/layout_override.json").read_text(encoding="utf-8"))
ALIAS = OV["date_fix"].get(inv, {})  # garbled dates, read by eye: line start -> what it means (only for finding the date, the text stays)
ADIJ = r"(?:(?:ad|m|od|d)\W?i[ij]?\W+)?"
swap = lambda t: re.sub(r"^\W*" + ADIJ + r"(\d{1,2})(?:[\W_]{0,3}(?:en?|n|r)(?![a-z]))?[\W_]{1,5}(?:(?:di[ts]+o|d\W{0,3}o?)[\W_]{1,4})?((?:%s))(?=\W|$)" % layout.WD, r"\2 \1", t, flags=re.I) if layout.TEXT_X and not DITO else t  # "2: donderdagh" -> "donderdagh 2"
fix = lambda t: swap(next((b + t[len(a):] for a, b in ALIAS.items() if t.startswith(a)), t))
for o in OV["pages"].get(inv, []):
    layout.OVERRIDE[(o["scan"], o["side"])] = o
layout.TEXT_X = OV.get("text_x", {}).get(inv)
layout.TEXT_X_SCAN = {"": layout.TEXT_X, **OV["text_x_scan"][inv]} if inv in OV.get("text_x_scan", {}) else {}
layout.MARGIN_FLOW = "--margins" in sys.argv
GEOM = layout.DITO_STYLE = DITO or "--geom" in sys.argv  # running heads recognised by their place on the page
MON = [(r"jan|iann?u", 1), (r"feb", 2), (r"m[ae]+r", 3), (r"ap+r", 4), (r"m[ae]+i?[jy]", 5), (r"jun", 6), (r"jul|jarij", 7), (r"[ad]?\w{0,3}ug+us", 8), (r"sep", 9), (r"o[cs]?[ct]+o", 10), (r"nov", 11), (r"dec", 12)]
month_of = lambda t: next((m for rx, m in MON if re.search(r"\b\d?\W?" + rx, t, re.I)), None)
DAY = re.compile(r"\W*(?:\d (?=\d\d\W))?(?:[ji]nde barck\W+)?(?:a\W?\W?o\W*16\d\d\W*)?(?:(?P<pre>[a-z]{3,10})\W+)?(?:adij\W*|den\W*)?(?P<n>\d\W{0,3}\d|\d|primo|s?ul\w{0,2}\W?\w*mo|ul\w?\W?o|p\W?r?\W?mo|p(?:\W?r\W?o?)?(?=\W+d|\W+2\W))(?:\W{0,3}(?:end?e?|tot|a)?\W{0,3}\d{1,2}\b){0,8}(?P<d>\W{0,4}(?:(?:e?n|e|r)?\W{0,3})?(?:(?=jan|feb|maert|april|maij|meij|junij|julij|augus|sept|octo|nove|dece)|[d8]\W{0,3}os?\b|di[ts]+o|en d|schoon))", re.I)
d0, d1 = dt.date.fromisoformat(d0), dt.date.fromisoformat(d1)
first, list_scan = int(first), int(list_scan)
URL = "https://www.nationaalarchief.nl/onderzoeken/archief/1.04.21/invnr/%%d/file/NL-HaNA_1.04.21_%%d_%%0%dd" % OV.get("label_width", {}).get(inv, 4)
HEAD = re.compile(r"\W*((nan|naa|tran|ran)g\w*k\w*|nan\w*sack\w*|op de lant\s?w\w*( van \w+ tot \w+)?|inde barck)?\W*(a\w?\W*)?\d{0,2}\W*((jannuar|julius|j[uú]l+ij|maeij|%s)\w*)?[\s.,:]*(a\W*o?\W*)?(16\d{2,3})?\W*(nangasack\w*)?\W*" % MONTHS, re.I)


def weekday(w):
    w = w.lower()
    if re.match(r"s[aoe]{1,2}t[eu]?r|z[ae]{1,2}t", w):
        return 5
    if re.match(r"s[ao]n|zon", w):
        return 6
    return next((n for p, n in (("ma", 0), ("di", 1), ("dy", 1), ("dg", 1), ("w", 2), ("d", 3), ("v", 4), ("tij", 4)) if w.startswith(p)), None)


def daynum(n):
    n = n.replace(" ", "")
    return int(n) if n.isdigit() else ("ult" if n.lower().startswith("ult") else 1)


NUMONLY = re.compile(r"\W*(?:\d{1,2}|p\W?r?\W?mo|ult\W?(?:im)?o)\W{0,3}(?:en|e|r|n)?\W{0,4}(?:d\W{0,3}o|do)\W*", re.I)
lines, lists = [], []
for x in sorted((ROOT / "data/01_raw_htr" / ("inv" + inv)).glob("*.xml")):
    scan = int(x.stem[-4:])
    if scan < first or scan in OV.get("skip", {}).get(inv, []):
        continue
    in_list = scan > list_scan
    page_month, pend = {}, ""
    for lid, t, side, kind in ordered(x, None if scan < list_scan else (list_rx if scan == list_scan else "")):
        if layout.TEXT_X and kind != "margin":
            t = re.sub(r"(?<=gh)(?:\s*[.\-:,]){2,}\s*(?=\d)", ". ", t)  # dotted leader between weekday and number: "Vrijdagh. . . . 5: d=o"
        if kind == "head":
            page_month[side] = month_of(t) or page_month.get(side)
            continue
        if GEOM and not DITO and not in_list and re.fullmatch(r"\W*(%s)\w*\W*" % MONTHS, t, re.I):
            continue  # month alone above the first entry of the month
        if GEOM and not DITO and not in_list and re.fullmatch(r"\W*%s\W*" % layout.WD, t, re.I):
            pend = (re.sub(r"[\W_]+$", ".", t + ".") if layout.TEXT_X else t) + " "  # weekday alone in the margin, the day number begins the text line
            continue
        if layout.TEXT_X and kind != "margin" and re.fullmatch(r"(?:\W*a\W{0,3}o\W*16\d\d)?\W*[ij]apan\W?\s?(?:ten|op ?de|in).{4,45}|\W*(%s)\w*[\W=r]{1,6}a\W{0,2}o\W{1,3}16\d\d\W*" % MONTHS, t, re.I):
            continue  # running head or month title read as text
        if layout.TEXT_X and layout.runhead(t) and "NORUNHEAD" not in os.environ:
            continue
        if DITO and layout.TEXT_X and kind != "margin" and re.fullmatch(r"\W*%s\W*" % layout.WD, t, re.I):
            pend = t + " "  # weekday as a heading above its number
            continue
        if DITO and layout.TEXT_X and pend and kind != "margin" and re.fullmatch(r"\W*(?:p?mo+\W*)?(?:[4-9]\d|\d{3})?\W*", t):
            continue  # the "d=o" over the day number, read as a line "90"
        if DITO and not in_list and kind == "out" and layout.MARGIN_NUM.fullmatch(t) or DITO and kind == "out" and re.fullmatch(r"(%s)\w*\W*(p\W?r?\W?mo)?\W*" % MONTHS, t, re.I):
            pend += t + " "  # number or month alone in the margin: belongs to the next line
            continue
        if layout.TEXT_X and not DITO and kind != "margin" and NUMONLY.fullmatch(t):
            pend = t + " "  # "17=e d=o" alone, the weekday begins the next line
            continue
        if pend and kind != "margin":
            if layout.TEXT_X and not DITO and NUMONLY.fullmatch(pend):
                if re.match(r"\W*\d", t):
                    pend = ""  # it was the catchword
            elif not DITO and ANCHOR.match(t):
                pend = ""
            if kind == "out" and DAY.match(norm_date(t)) and re.fullmatch(r"[\W\d]*", pend):
                pend = ""  # stray folio digit above a complete date
            t, kind, pend = pend + t, "out", ""
        if scan == list_scan and re.search(list_rx, t, re.I):
            in_list = True
        if sum(c.isalpha() for c in t) < 2 and (not in_list or not re.search(r"\d", t)) or (
                kind == "margin" and (len(t) <= 6 and not re.search(r"\d", t) or t.upper() == t and len(t) < 12)):
            continue  # stamps, blots, lone digits
        (lists if in_list else lines).append({"scan": scan, "side": side, "m": kind == "margin", "t": t, "out": kind == "out", "mon": page_month.get(side),
                                              "head": not in_list and not GEOM and len(t) > 3 and bool(HEAD.fullmatch(t))})

if os.environ.get("DROPHALF"):  # "264R": a half page that belongs to another diary
    lines = [l for l in lines if "%d%s" % (l["scan"], l["side"] if l["side"] in ("L", "R") else "LR"[l["side"]]) not in os.environ["DROPHALF"].split(",")]
# pages bound in the wrong order, read by eye: {"095": [[84, "L"], [85, "R"], ...]} = the right order of these half pages
H = [tuple(x) for x in OV.get("halves", {}).get(inv, [])]
if H and any((l["scan"], l["side"]) in H for l in lines):
    at = next(i for i, l in enumerate(lines) if (l["scan"], l["side"]) in H)
    lines = [l for l in lines[:at]] + [l for h in H for l in lines if (l["scan"], l["side"]) == h] + [l for l in lines[at:] if (l["scan"], l["side"]) not in H]

# catchword: the last short line of a page repeats the first word of the next page -> drop it
pages = {}
for l in lines:
    if not l["head"] and not l["m"]:
        pages.setdefault((l["scan"], l["side"]), []).append(l)
L2 = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
catch = []
for a, b in zip(list(pages.values()), list(pages.values())[1:]):
    w, n = L2(a[-1]["t"]), L2(b[0]["t"])
    if len(a) > 3 and len(a[-1]["t"].split()) <= 3 and len(w) >= 2 and (n.startswith(w[:max(3, len(w) - 2)]) or n[:4] == w[:4] or DITO and (
            re.match(r"\d+", w) and re.match(r"\d+", n) and re.match(r"\d+", w)[0] == re.match(r"\d+", n)[0]
            or SequenceMatcher(None, w, n[:len(w)]).ratio() >= 0.7)):
        catch.append(a[-1])
print("CATCHWORDS dropped:", len(catch), [c["t"] for c in catch][:200])
lines = [l for l in lines if not any(l is c for c in catch)]

S = []  # split a line where a date sits inside it
for l in lines:
    pts = sorted({0, len(l["t"])} | ({m.start() for m in ANCHOR.finditer(l["t"]) if not (layout.TEXT_X and NUMONLY.fullmatch(l["t"][:m.start()]))} if not l["head"] and not DITO else set()))
    S += [{**l, "t": l["t"][a:b].strip()} for a, b in zip(pts, pts[1:]) if l["t"][a:b].strip()]
lines = S

NUMFIRST = layout.TEXT_X and sum(bool(re.match(r"\W*" + ADIJ + r"\d{1,2}\W{0,3}e?n?\W{0,4}d(?:\W{0,3}|it)o\W{1,4}%s" % layout.WD, l["t"], re.I)) for l in lines) > 60  # "17=e d=o dinsdagh"
NUMFIRST = NUMFIRST and sum(bool(ANCHOR.match(l["t"].lstrip())) for l in lines) < 60  # both kinds in one volume (102): take both
STARTNUM = re.compile(r"\W*(?:den\W+)?" + ADIJ + r"(?:\w{1,2}\W{0,4})?(?:\d|p\W?r?\W?mo|ult|d\W?o\b)", re.I)
# date-like lines -> best strictly increasing date sequence (dynamic programming)
LOSTNUM = re.compile(r"\W*(?:\w{1,2}\W{1,3})?(?:d\W{0,2}o|do)\W{1,4}((?:%s))\b" % layout.WD, re.I)
NOWD = re.compile(r"\s*(p[=„:.]?r?[=„:.]?mo|primo|ult[=„:.]?(?:imo|o)|\d{1,2})[\s.:e=„]{0,4}(?:d[:„=.°]?\s?o\b|dito\b)", re.I)
cand = []
for i, l in enumerate(lines):
    if DITO:
        m = (l["out"] or fix(l["t"]) != l["t"]) and DAY.match(norm_date(fix(l["t"])))
        if m:
            n = re.sub(r"\W", "", m["n"])
            if re.match(r"\d[ .:,]+\d", m["n"]) and (int(n) > 31 or int(n[1]) == int(n[0]) + 1 and re.search("[.:,]", m["n"])):
                n = n[0]  # "4. 5 en 6: d=o", "2:3:4:5: ditto"
            cand.append((i, None, int(n) if n.isdigit() else ("ult" if re.match("s?ul", n, re.I) else 1), month_of(m["pre"] or "") or 0, l["mon"]))
        continue
    m = None if l["head"] else ANCHOR.match(fix(l["t"]))
    if m and NUMFIRST and not re.match(r"\W*" + ADIJ + r"(?:\w\W{0,3})?\d|\W*p\W?r?\W?mo", l["t"]) and fix(l["t"]) == l["t"]:
        m = None
    if m:
        cand.append((i, weekday(m["wd"]), daynum(m["n"])))
    elif not l["head"] and NOWD.match(fix(l["t"])) and not re.match(r"\W*1\W{0,4}d\W{0,2}o\b\W*(?:van|na|naar|uijt|uyt|[-„]\W*[-„A-Za-z])", l["t"], re.I):  # "1 d:o van Canton": a ship in a list
        cand.append((i, None, daynum(NOWD.match(fix(l["t"]))[1])))
    elif layout.TEXT_X and not l["head"] and not l["m"] and LOSTNUM.match(l["t"]):
        cand.append((i, weekday(LOSTNUM.match(l["t"])[1]), None))  # the number before "d=o dijnsdagh" was not read
days = [d0 + dt.timedelta(k) for k in range((d1 - d0).days + 1)]


def score(c, d):
    nm = (d + dt.timedelta(1)).month != d.month if c[2] == "ult" else d.day == c[2]
    if DITO:  # month written with the date, or the running head of the page (a page may run into the next month)
        if not nm or c[3] and c[3] != d.month or not c[3] and c[4] and (d.month - c[4]) % 12 not in (0, 1, 11):
            return None
        if c[3]:
            return 8  # the month is written out: worth more than a few unnamed days
        return 3 if not c[4] or (d.month - c[4]) % 12 == 0 or c[3] else 1.5
    if c[1] is None:
        return 1.2 if nm else None
    wm = d.weekday() == c[1]
    return 3 if wm and nm else 0.9 if nm else 0.8 if wm else None


best = []
for k, c in enumerate(cand):
    cur = {}
    for di, d in enumerate(days):
        s = score(c, d)
        if s is None:
            continue
        b, prev = s - 0.02 * di, None
        for j in range(max(0, k - 8), k):
            for dj, (sj, _) in best[j].items():
                if dj < di and sj + s - 0.02 * (di - dj - 1) - 0.1 * (k - j - 1) > b:
                    b, prev = sj + s - 0.02 * (di - dj - 1) - 0.1 * (k - j - 1), (j, dj)
        cur[di] = (b, prev)
    best.append(cur)
_, k, di = max((v[0], k, di) for k, b in enumerate(best) for di, v in b.items())
chain = [(k, di)]
while best[k][di][1]:
    k, di = best[k][di][1]
    chain.append((k, di))
used = {k for k, _ in chain}
start = {cand[k][0]: (days[di], "high" if score(cand[k], days[di]) >= 3 or DITO else "low") for k, di in chain}

# days still missing: look inside the previous entry for a line that starts like that weekday (garbled "Sordach, 22", "Ongsdach 28")
NAMES = ["maendach", "dingsdach", "woensdach", "donderdach", "vrijdach", "saterdach", "sondach"]
pos = [] if DITO else sorted(start)  # this kind of diary skips days on purpose
filled = []
for a, b in zip(pos, pos[1:] + [len(lines)]):
    d, nxt = start[a][0] + dt.timedelta(1), start[b][0] if b in start else d1 + dt.timedelta(1)
    while d < nxt:
        name, hits = NAMES[d.weekday()], []
        for i in range(a + 1, b):
            if NUMFIRST and not STARTNUM.match(lines[i]["t"]):
                continue
            w = re.sub(r"[^a-z]", "", lines[i]["t"].lower())
            r = max(SequenceMatcher(None, w[o:o + len(name) + x], name).ratio() for o in (0, 3) for x in (-1, 0, 1))
            num = re.search(r"\b%d\b" % d.day, lines[i]["t"][:24]) or (d.day == 1 and re.search(r"\bp[=:r.]?r?[=:.]?m?o?\b", lines[i]["t"][:24]))
            if d.day == 1 and re.match(r"\W*eerste\s+d", lines[i]["t"], re.I):
                r, num = 1, True  # "Eerste dito Paeschdagh"
            if re.match(r"\W*d[ae]gh?\W+%d\W{0,3}d" % d.day, lines[i]["t"], re.I):
                r, num = 1, True  # first half of the weekday lost: "dagh 8. d:o"
            if r >= 0.85 or (num and r >= 0.55):
                hits.append((r + (0.3 if num else 0), i))
        if hits:
            i = max(hits)[1]
            start[i], a = (d, "fuzzy"), i
            filled.append((str(d), lines[i]["t"][:40]))
        d += dt.timedelta(1)
if DITO:  # a missing day may stand at the line start without being outdented
    pos = sorted(start)
    for a, b in zip(pos, pos[1:] + [len(lines)]):
        d, nxt = start[a][0] + dt.timedelta(1), start[b][0] if b in start else d1 + dt.timedelta(1)
        while d < nxt:
            i = next((i for i in range(a + 1, b) if not lines[i]["m"] and re.match(r"\W*(?:[IJA]d[ij]+\s)?%d\W{0,3}d\W{0,3}[oe]s?\b(?:\W*$|\W+(?!%s)[a-z].{18})" % (d.day, r"(?:stx|p\W?s|catt|caff|picol|stuc|wit|swart|rood|divers|geel)"), lines[i]["t"], re.I)), None)
            if i:
                start[i], a = (d, "fuzzy"), i
                filled.append((str(d), lines[i]["t"][:40]))
            d += dt.timedelta(1)
print("FILLED:", filled)

entries, cur, cnt, key = [], None, {}, None


def new(scan, date, conf, typ):
    cnt[scan] = cnt.get(scan, 0) + 1
    e = {"entry_id": "inv%s_s%04d_%02d" % (inv, scan, cnt[scan]), "type": typ, "scan_start": scan, "scan_end": scan,
         "date": date and str(date), "date_conf": conf, "image_url": URL % (int(inv), int(inv), scan), "lines": []}
    entries.append(e)
    return e


for i, l in enumerate(lines):
    if i in start:
        cur = new(l["scan"], *start[i], "day")
    elif cur is None:
        cur = new(l["scan"], None, "", "title")
    if not l["head"]:
        cur["scan_end"] = l["scan"]
        cur["lines"].append({"t": l["t"], "m": l["m"], "s": l["scan"]})
for l in lists:
    if (l["scan"], l["side"]) != key:
        cur, key = new(l["scan"], None, "", "list"), (l["scan"], l["side"])
    cur["lines"].append({"t": l["t"], "m": False, "s": l["scan"]})
if layout.MARGIN_FLOW:
    for e in entries:
        e["lines"].sort(key=lambda l: l["m"])
for o in OV.get("move", {}).get(inv, []):  # lines that ended up in the wrong day, read by eye; without "to" the line is dropped (stray catchword)
    e = next(e for e in entries if e["date"] == o["from"])
    k = next(k for k, l in enumerate(e["lines"]) if l["t"].startswith(o["line"]))
    l = e["lines"].pop(k)
    if "to" in o:
        next(e for e in entries if e["date"] == o["to"])["lines"].insert(o["at"], l)
if "--lead" in sys.argv:  # "5. 6. 7. 8. en / Dingsdag den 9. d:o ...": the numbers in front belong to the next entry, which is dated by the first of them
    HD = re.compile(r"(?:\S{1,12}\s+){0,3}Comptoir\W{1,3}[a-z0-9]{6,16}[\Wa-z0-9]{0,9}|(?:%s|jul|jun|janiar)[a-z]*\W{1,3}a.{0,3}\W{1,3}16\d{0,2}\W*" % MONTHS, re.I)
    for e in entries[1:]:
        e["lines"] = [l for k, l in enumerate(e["lines"]) if k == 0 or not HD.fullmatch(l["t"]) or print("HEAD in text dropped", e["date"], l["t"])]
    for e, n in zip(entries, entries[1:]):
        while e["lines"] and re.fullmatch(r".{0,16}Comptoir\W{1,3}\w{6,14}\W*|(?:%s|jul|jun)\w*\W{1,3}a\W{0,2}o?\W{1,3}16\d{0,2}\W*" % MONTHS, e["lines"][-1]["t"], re.I):
            print("HEAD in text dropped", e["date"], e["lines"].pop()["t"])
        l = e["lines"][-1] if e["lines"] else None
        m = l and n["type"] == "day" and re.fullmatch(r"\W*(\d{1,2})\b(?:[\d\W]|en\b|[oes]\b)*(?:(?:en|ende|end|e)\W*)+", fix(l["t"]))
        if m:
            d = dt.date.fromisoformat(n["date"])
            f = next((d - dt.timedelta(k) for k in range(1, 12) if (d - dt.timedelta(k)).day == int(m[1])), None)
            if f and str(f) > e["date"]:
                n["lines"].insert(0, e["lines"].pop())
                n["date"] = str(f)
            else:
                print("LEAD not understood", e["date"], l["t"], n["date"])
for a, b in OV.get("merge", {}).get(inv, []):  # "Donderdach 25. 26. 27. en / Sondagh 28 d:o ...": one note for several days, dated by its first day
    x, y = (next(e for e in entries if e["date"] == d) for d in (a, b))
    x["lines"] += y["lines"]
    x["scan_end"] = y["scan_end"]
    entries.remove(y)
if DITO:  # catchword of the next day ("17. 18. 19 en 20 d:o") left at the end of an entry
    for e, n in zip(entries, entries[1:]):
        k = next((k for k in range(len(e["lines"]) - 1, 0, -1) if not e["lines"][k]["m"]), 0)
        w, t = L2(e["lines"][k]["t"]) if k else "", L2(n["lines"][0]["t"]) if n["lines"] else ""
        if w[:1].isdigit() and len(w) < 22 and DAY.match(norm_date(e["lines"][k]["t"])) and SequenceMatcher(None, w, t[:len(w)]).ratio() >= 0.7:
            print("CATCHWORD at the end of", e["date"], e["lines"].pop(k)["t"])
entries = [e for e in entries if e["type"] != "list" or sum(c.isalpha() for l in e["lines"] for c in l["t"]) >= 10]  # blank end papers
(ROOT / "data/02_parsed_entries" / ("inv%s.json" % inv)).write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")

W = lambda e: sum(len(l["t"].split()) for l in e["lines"])
dd = [e for e in entries if e["type"] == "day"]
have = {e["date"] for e in dd}
print("entries", len(entries), {t: (sum(e["type"] == t for e in entries), sum(W(e) for e in entries if e["type"] == t)) for t in ("title", "day", "list")})
print("LOW:", *[(e["entry_id"], e["date"], e["lines"][0]["t"][:40]) for e in dd if e["date_conf"] == "low"], sep="\n  ")
print("NO ENTRY:", " ".join(str(d)[5:] + "一二三四五六日"[d.weekday()] for d in days if str(d) not in have))
print("REJECTED:", *[(lines[c[0]]["scan"], lines[c[0]]["t"][:60]) for k, c in enumerate(cand) if k not in used], sep="\n  ")
print("HEADS:", sorted({l["t"] for l in lines if l["head"]}))
