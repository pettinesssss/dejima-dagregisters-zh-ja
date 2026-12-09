"""Reading order for one Loghi PageXML scan -> list of (line_id, text, side, kind).
side: 0 left / 1 right page; kind: main / margin. Fixes on top of the older reorder.py:
- baselines that run across the gutter (left line end joined to a right-page date) are split there;
- a date written alone in the margin is put right before the main line at its height;
- goods lists (two columns per page half) are read column by column."""
import re
import xml.etree.ElementTree as ET

WD = (r"(?:ma[ae]?n|maer(?=d)|woo?r(?=s)|wijn(?=s)|d[iyg][ejy]?n|ding|[wv]oe?n|we{1,2}n|wo[eo]n|dond|donn|dor?nd|derd|vr[iy]|tijs|s[aoe]{1,2}t[eu]?r|s[oa]{1,2}n|zon|z[ae]{1,2}t)[a-z]*?[-„]?"
      r"(?:d[aeo]{0,2}[a-z]{0,4}|bosch|sack)")
NUM = r"(?:\d\s?\d|\d|p[=„:.]?r?[=„:.]?[mn]?o\b|p[=„:.]r\b|prmo|primo|ult[=„:.]?\w*)"
ANCHOR = re.compile(r"\b(?P<wd>" + WD + r")[\s.:,'„-]{0,4}(?:den\s+)?(?P<n>" + NUM + r")(?![\d½¼¾])", re.I)
MONTHS = "januar|februar|febr|maert|maart|april|meij|maij|junij|julij|august|septemb|octob|novemb|decemb"
DITO = re.compile(r"\W*(?:\d{1,2}\W{0,4}(?:%s|jul|jun)|(?:\d{1,2}(?:\W?e?n|\W?e)?|ul\w{0,3}mo|primo|p\W?r?\W?(?:mo|o)|p\W?r)\b(?:\W{0,3}(?:end?e?|en|e|n|tot)?\W{0,3}\d{1,2}\b){0,8}\W*(?:end?|e|n)?\W*(?:[d8]\W{0,2}o\b|di[ts]+o))" % MONTHS, re.I)


def norm_date(t):
    """ordinals and connectives in a date, only for recognising it: "6=e en=r 7=en d=o" -> "6 en 7 d=o" """
    h, r = t[:45], t[45:]
    h = re.sub(r"=end=", "=en d=", h)
    h = re.sub(r"(\d)\s?[:.]?=\s?(?:en|e|n)?\b(?!\s?d\W?o)", r"\1, ", h)
    h = re.sub(r"(\d)\s?[:.']\s?(?:(?:en|e|n)\b(?!\s?\d)|(?<=')\s)(?!\s?d\W?o)", r"\1, ", h)
    h = re.sub(r"\b(en|end)=(?:r|o|e|re|de)\b", r"\1", h)
    h = re.sub(r"^\W*((?:[A-Z][a-z.]+ )?)[PD]=(?:r|mo|m)\b", r"\1P=mo", h, flags=re.I)
    h = re.sub(r"^\W*((?:[A-Z][a-z.]+ (?:16\d\d\W+)?)?)p\. ?r?\W{0,2}(?:m?o)\b(?=\W+d)", r"\1P=mo", h, flags=re.I)
    return re.sub(r"^\W*ult=(?:m|mo)\b", "ultimo", h, flags=re.I) + r


HEADS = ["japanintcomptoirtotnangasacki", "japanindestadtjedo", "japanopdereijsevanjedo", "japanopdehoffreijsenajedo", "japanindestadtosacca"]


def runhead(t):
    """garbled running head ("A:o 1684. Iapan in 't N: Comptoir tot Nangasaekt")"""
    from difflib import SequenceMatcher
    w = re.sub(r"[^a-z]", "", re.sub(r"(?i)a\W{0,3}o", "", t).lower()).replace("iapan", "japan")
    return 12 < len(w) < 40 and len(t) < 62 and ("apa" in w[:7] or re.search(r"comp\w{0,4}ir|compt?\w{0,4}tot", w)) and max(SequenceMatcher(None, w, h, autojunk=False).ratio() for h in HEADS) > 0.68


DITO_STYLE = False  # set by ingest.py --dito: the diary marks days only by an outdented number ("11. dito"), no weekday
MARGIN_FLOW = False  # ingest.py --margins: many later notes in the margin; they go to the entry at their height
MARGIN_NUM = re.compile(r"\W*(\d{1,2}|s?ul\w*mo|p\W?r?\W?mo)\W*", re.I)


def parse(path):
    root = ET.parse(path).getroot()
    page = next(e for e in root.iter() if e.tag.endswith("}Page"))
    W, H = int(page.get("imageWidth")), int(page.get("imageHeight"))
    out = []
    for tl in root.iter():
        if not tl.tag.endswith("}TextLine"):
            continue
        bl = next((e.get("points") for e in tl if e.tag.endswith("}Baseline")), "") or ""
        pts = [tuple(map(int, p.split(","))) for p in bl.split() if "," in p]
        txt = ""
        for te in tl:
            if te.tag.endswith("}TextEquiv"):
                for u in te:
                    if u.tag.endswith("}Unicode"):
                        txt = u.text or ""
        if pts and txt.strip():
            xs = [p[0] for p in pts]
            out.append({"id": tl.get("id"), "t": txt.strip(), "x0": min(xs), "x1": max(xs), "y": sum(p[1] for p in pts) / len(pts), "W": W, "H": H})
    return W, H, out


def gutter(W, L):
    best, bx = None, W // 2
    for x in range(int(W * 0.46), int(W * 0.56), max(1, W // 400)):
        n = sum(1 for l in L if l["x0"] < x < l["x1"])
        if best is None or n < best or (n == best and abs(x - W * 0.51) < abs(bx - W * 0.51)):
            best, bx = n, x
    return bx


def split_cross(L, g, W):
    out = []
    for l in L:
        if l["x0"] < g - 0.08 * W and l["x1"] > g + 0.08 * W and l["x1"] - l["x0"] > 0.4 * W:
            cut = int(len(l["t"]) * (g - l["x0"]) / (l["x1"] - l["x0"]))
            ms = [m.start() for m in ANCHOR.finditer(l["t"]) if m.start() > 0 and abs(m.start() - cut) < 0.3 * len(l["t"])]
            sp = ms or [i for i, c in enumerate(l["t"]) if c == " "]
            cut = min(sp, key=lambda s: abs(s - cut)) if sp else cut
            out.append({**l, "id": l["id"] + "a", "t": l["t"][:cut].strip(), "x1": g})
            out.append({**l, "id": l["id"] + "b", "t": l["t"][cut:].strip(), "x0": g})
        else:
            out.append(l)
    return out


TEXT_X_SCAN = {}  # config/layout_override.json "text_x_scan": {scan: text_x of that scan only}, written by tools/textx_scan.py
TEXT_X = None  # config/layout_override.json "text_x": (left page, right page) where the text column starts, when a column of summaries stands left of it
#                a third value: where the text ends on the right page, when the summaries stand right of it there
HEAD_LINE = re.compile(r"comptoir|reijse|stadt|a\W{0,2}o?\W{1,4}16", re.I)


def summary_column(L, side):
    """the summary in the left column and the text beside it are often read as one line: cut it where the text column starts -> lines, running heads, x of the text"""
    W, H = L[0]["W"], L[0]["H"]
    near = sorted(l["x0"] for l in L if abs(l["x0"] - TEXT_X[side] * W) < 0.03 * W)
    x = near[len(near) // 2] if len(near) > 3 else TEXT_X[side] * W
    top = [l for l in L if l["y"] < 0.153 * H and HEAD_LINE.search(l["t"]) and (l["y"] < 0.092 * H or l["x1"] - l["x0"] < 0.28 * W or re.match(r"\W*[IJ]apan in", l["t"], re.I))]
    S = []
    for l in (l for l in L if l not in top):
        if l["x0"] < x - 0.04 * W and l["x1"] > x + 0.1 * W and not re.match(r"\W*(?:%s|[a-z]{2,8}\s?da[ec]?[cg]h)" % WD, l["t"], re.I):
            cut = len(l["t"]) * (x - l["x0"]) / (l["x1"] - l["x0"])
            sp = [i for i, c in enumerate(l["t"]) if c == " "]
            c = min(sp, key=lambda i: abs(i - cut - 0.5)) if sp else 0
            m = DITO_STYLE and re.search(r"(?:^|\s)((?:\d{1,2}|p\W?r?\W?mo|ult\W?mo)(?:\W{0,2}en?)?\W{0,4}(?:[d8]\W{0,2}os?\W*)?)$", l["t"][:c], re.I)
            if m:
                c = m.start(1)  # the number of the day stands between the summary and the text
            if 0 < c:
                S += [{**l, "id": l["id"] + "a", "t": l["t"][:c].strip(), "x1": x - 0.01 * W}, {**l, "id": l["id"] + "b", "t": l["t"][c:].strip(), "x0": x}]
                continue
        if side and len(TEXT_X) > 2 and l["x0"] < x + 0.12 * W and l["x1"] > (TEXT_X[2] + 0.035) * W:
            cut = len(l["t"]) * (TEXT_X[2] * W - l["x0"]) / (l["x1"] - l["x0"])
            sp = [i for i, c in enumerate(l["t"]) if c == " "]
            c = min(sp, key=lambda i: abs(i - cut)) if sp else 0
            if c:
                S += [{**l, "id": l["id"] + "a", "t": l["t"][:c].strip(), "x1": int(TEXT_X[2] * W)}, {**l, "id": l["id"] + "b", "t": l["t"][c:].strip(), "x0": int((TEXT_X[2] + 0.01) * W)}]
                continue
        S.append(l)
    return S, top, x


def page_order(L, side):
    if not L:
        return []
    heads = []
    if TEXT_X:
        L, heads, tx = summary_column(L, side)
        if not L:
            return []
    widths = sorted(l["x1"] - l["x0"] for l in L)
    big = [l for l in L if l["x1"] - l["x0"] >= 0.5 * widths[int(len(widths) * 0.8)]] or L
    mx0 = sorted(l["x0"] for l in big)[len(big) // 2]
    mx1 = sorted(l["x1"] for l in big)[len(big) // 2]
    main, margin, dates, top = [], [], [], heads
    if TEXT_X:
        mx0 = tx
    for l in L:
        if DITO_STYLE and l["y"] < 0.086 * l["H"] and l["x1"] - l["x0"] < 0.2 * l["W"]:
            top.append(l)  # running head: month, place, folio
            continue
        if DITO_STYLE and MARGIN_NUM.fullmatch(l["t"]) and l["x1"] < mx0 + 0.02 * l["W"] and mx0 - l["x0"] < 0.08 * l["W"]:
            dates.append(l)
            continue
        if TEXT_X and side and len(TEXT_X) > 2 and l["x0"] > (TEXT_X[2] - 0.025) * l["W"] and l["y"] < 0.91 * l["H"] and not re.match(r"\W*%s\W*$" % WD, l["t"], re.I):
            margin.append(l)
            continue
        ov = min(l["x1"], mx1) - max(l["x0"], mx0)
        wide = l["x1"] - l["x0"] > 0.2 * l["W"] and l["x0"] > mx0 - 0.03 * l["W"] or MARGIN_FLOW and l["x0"] > mx0 - 0.01 * l["W"]  # text line on a page that is mostly a goods list: no margin note
        if ov > 0.5 * (l["x1"] - l["x0"]) or wide:
            main.append(l)
        elif re.match(r"\s*(?:%s|%s|[a-z]{2,7}\s?da[ec]?[cg]h)" % (WD, MONTHS), l["t"], re.I) or DITO.match(norm_date(l["t"])):
            dates.append(l)
        else:
            margin.append(l)
    key = {id(l): (l["y"], 1) for l in main}
    ys = sorted(l["y"] for l in big)
    gaps = sorted(b - a for a, b in zip(ys, ys[1:]))
    pitch = gaps[len(gaps) // 2] if gaps else 0
    for d in dates:  # a date alone in the margin goes before the main line at its height
        near = min((m for m in main if m["x1"] > d["x1"]), key=lambda m: abs(m["y"] - d["y"]), default=None)
        snap = near and len(d["t"]) < 25 and abs(near["y"] - d["y"]) < 0.45 * pitch and not ANCHOR.match(near["t"])
        key[id(d)] = (near["y"] if snap else d["y"], 0)
    flow = sorted(main + dates, key=lambda l: key[id(l)])
    if MARGIN_FLOW and main:
        out = [(l["id"], l["t"], side, "head") for l in top]
        M = sorted(margin, key=lambda l: l["y"])
        blocks = []
        for l in M:
            if blocks and l["y"] - blocks[-1][-1]["y"] < 1.7 * pitch:
                blocks[-1].append(l)
            else:
                blocks.append([l])
        at = {}
        for b in blocks:  # after the last text line that is not clearly below the top of the note
            i = max((i for i, l in enumerate(flow) if l["y"] <= b[0]["y"] + 0.6 * pitch), default=-1)
            at.setdefault(i, []).extend(b)
        for i in range(-1, len(flow)):
            if i >= 0:
                l = flow[i]
                out.append((l["id"], l["t"], side, "out" if l["x0"] < mx0 - 0.01 * l["W"] else "main"))
            out += [(l["id"], l["t"], side, "margin") for l in at.get(i, [])]
        return out
    return [(l["id"], l["t"], side, "head") for l in top] + \
           [(l["id"], l["t"], side, "out" if DITO_STYLE and l["x0"] < mx0 - 0.01 * l["W"] else "main") for l in flow] + \
           [(l["id"], l["t"], side, "margin") for l in sorted(margin, key=lambda l: (l["y"], l["x0"]))]


PRICE_BIT = re.compile(r"""[\s\d.,:;–—\-„"'/½¼¾eaàâ@°oOtTfFpPicolsCI=&]*""")


def column_order(L, side):
    """Goods list, read column by column. Price fragments are joined to the goods line left of them at the same height;
    lines that run across the middle (headings, price tables) are read as one column."""
    L = sorted(L, key=lambda l: l["y"])
    x0, x1 = min(l["x0"] for l in L), max(l["x1"] for l in L)
    w = x1 - x0
    goods = [dict(l) for l in L if not (PRICE_BIT.fullmatch(l["t"]) and l["x1"] - l["x0"] < 0.3 * w)]
    ys = [l["y"] for l in goods if l["x0"] < x0 + 0.4 * w]
    gaps = sorted(b - a for a, b in zip(ys, ys[1:]))
    pitch = gaps[len(gaps) // 2] if gaps else 60
    ids = {l["id"] for l in goods}
    bits = {}
    for b in (l for l in L if l["id"] not in ids):
        near = [g for g in goods if g["x1"] < b["x0"] + 0.03 * w and abs(g["y"] - b["y"]) < 0.55 * pitch]
        if near and re.search(r"\d|icol", b["t"]):
            bits.setdefault(max(near, key=lambda g: (g["x1"], -abs(g["y"] - b["y"])))["id"], []).append(b)
    for g in goods:
        for b in sorted(bits.get(g["id"], []), key=lambda b: b["x0"]):
            g["t"] += "  " + b["t"]
            g["x1"] = max(g["x1"], b["x1"])
    narrow = [l for l in goods if l["x1"] - l["x0"] < 0.55 * w] or goods
    xs = [x0 + w * f / 100 for f in range(40, 63)]
    c = min(xs, key=lambda x: (sum(1 for l in narrow if l["x0"] < x < l["x1"]), abs(x - (x0 + x1) / 2)))
    out, a, b = [], [], []

    def flush(a, b):  # really two columns only if lines stand side by side
        side_by_side = sum(any(abs(x["y"] - y["y"]) < 0.5 * pitch for x in a) for y in b)
        return a + b if side_by_side >= 0.3 * min(len(a), len(b)) else sorted(a + b, key=lambda l: l["y"])
    for l in goods:
        if l["x0"] < c - 0.06 * w and l["x1"] > c + 0.08 * w:
            out += flush(a, b) + [l]
            a, b = [], []
        else:
            (a if (l["x0"] + l["x1"]) / 2 < c else b).append(l)
    return [(l["id"], l["t"], side, "main") for l in out + flush(a, b)]


OVERRIDE = {}  # (scan, side) -> {"from": y, "to": y, "col": x} as fractions: question-and-answer pages, from config/layout_override.json


def interrogation(L, o, W, H):
    """numbered questions in the right column, answers in the left one ("in margine") -> question, answer, question, ..."""
    c, S = o["col"] * W, []
    for l in L:
        if l["x0"] < c - 0.04 * W and l["x1"] > c + 0.04 * W:  # both columns joined in one line
            cut = int(len(l["t"]) * (c - l["x0"]) / (l["x1"] - l["x0"]))
            caps = [m.start() for m in re.finditer(r"(?<= )(?:Off|Op|Wat|Wanneer|Hoe\w*|Van|Uijt|In|Waar\w*|— )", l["t"]) if abs(m.start() - cut) < 0.3 * len(l["t"])]
            caps = caps or [i + 1 for i, ch in enumerate(l["t"]) if ch == " "]
            cut = min(caps, key=lambda i: abs(i - cut)) if caps else cut
            S += [{**l, "t": l["t"][:cut].strip(), "x1": c - 1}, {**l, "t": l["t"][cut:].strip(" —"), "x0": c + 1}]
        else:
            S.append(l)
    nums = sorted((l for l in S if re.fullmatch(r"\W*\d{1,2}\W*", l["t"])), key=lambda l: l["y"])
    S = sorted((l for l in S if l not in nums), key=lambda l: l["y"])
    edges = [0] + [n["y"] for n in nums] + [10 ** 9]
    out = []
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        B = [l for l in S if a <= l["y"] < b]
        q, r = [l for l in B if l["x0"] >= c - 0.01 * W], [l for l in B if l["x0"] < c - 0.01 * W]
        if q:
            q[0] = {**q[0], "t": ("Vrage %s " % nums[k - 1]["t"].strip() if k else "") + q[0]["t"]}
        if r:
            r[0] = {**r[0], "t": "Antwoort: " + r[0]["t"] if k else r[0]["t"]}
        out += q + r
    return out


def ordered(path, list_from=None):
    """list_from: None = diary text; "" = whole scan is a goods list; regex = list starts at the first matching line."""
    global TEXT_X
    TEXT_X = TEXT_X_SCAN.get(str(path)[-8:-4].lstrip("0"), TEXT_X_SCAN.get("", TEXT_X))
    W, H, L = parse(path)
    if W <= H or not L:
        return page_order(L, 0)
    g = gutter(W, L)
    L = split_cross(L, g, W)
    out = []
    for side in (0, 1):
        P = [l for l in L if ((l["x0"] + l["x1"]) / 2 >= g) == bool(side)]
        hit = list_from and next((l for l in P if re.search(list_from, l["t"], re.I)), None)
        if not P:
            continue
        o = OVERRIDE.get((int(str(path)[-8:-4]), side))
        if o:
            R = [l for l in P if o["from"] * H <= l["y"] < o["to"] * H]
            out += page_order([l for l in P if l["y"] < o["from"] * H], side)
            out += [(l["id"], l["t"], side, "main") for l in interrogation(R, o, W, H)]
            out += page_order([l for l in P if l["y"] >= o["to"] * H], side)
        elif list_from is None or (list_from and not hit):
            out += page_order(P, side)
        elif list_from == "":
            out += column_order(P, side)
        else:
            out += page_order([l for l in P if l["y"] < hit["y"] - 5], side)
            rest = [l for l in P if l["y"] >= hit["y"] - 5]
            head = [l for l in rest if l["y"] - hit["y"] < 130 and l["x1"] - l["x0"] > 0.2 * W]
            out += [(l["id"], l["t"], side, "main") for l in sorted(head, key=lambda l: l["y"])]
            rest = [l for l in rest if l not in head]
            out += column_order(rest, side) if rest else []
            list_from = ""
    return out
