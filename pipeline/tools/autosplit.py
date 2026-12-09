"""Missed day starts inside an entry, split without asking when number, ordinal mark or weekday, and the gap to the next entry agree; what stays doubtful is printed in short.
Run after ingest.py, first_day.py. The cuts are kept in config/edit_days.json. usage: autosplit.py 092 [dry]"""
import datetime as dt, json, re, subprocess, sys
from difflib import SequenceMatcher
NAMES = ["maendach", "dingsdach", "woensdach", "donderdach", "vrijdach", "saterdach", "sondach"]
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
R = "C:/NTH/dejima-dagregisters-pipeline/"; v = sys.argv[1]
E = json.load(open(R + "data/02_parsed_entries/inv%s.json" % v, encoding="utf-8"))
D = dt.date.fromisoformat
WK = [("ma", 0), ("mo", 0), ("di", 1), ("dij", 1), ("dy", 1), ("zij", 1), ("w", 2), ("do", 3), ("v", 4), ("fr", 4), ("sat", 5), ("zat", 5), ("sa", 5), ("so", 6), ("zo", 6)]
WDR = re.compile(r"(?i)\b([a-z]{2,10}?)\W{0,3}da?[cgh]{1,3}s?\b")


def weekday(t):
    m = WDR.search(t)
    return next((n for a, n in WK if m[1].lower().startswith(a)), None) if m else None


HEAD = re.compile(r"(?i)^\W*(?:[a-z]{3,10}\W{1,5})?(?:den\W+|adij\W+)?((?:\d\W?){1,2}(?:\W{0,4}(?:en|e|n|r|de|ende|tot|a)?\W{0,4}(?:en\b\W{0,3})?\d{1,2}){0,9})(?!\d)\W{0,4}(en|n|e|r|rn|de|s|te|ste|sten|den)?\b(\W{0,4})(?:(?:jan|feb|m[ae]+r|apr|m[ae]i?j|jun|jul|aug|sep|o[ck]t|nov|dec)\w*\W{1,4}(?:a\W?o\W+1\d{3}\W+)?)?(d\W{0,2}[o0]\b|dito\b|do\b|[a-z]{2,10}\W{0,2}da[cg])")
FIRST = re.compile(r"(?i)^\W*(?:den\W+)?(p\W?r?\W?m[oa]|primo|ult\W?[oi]?m?o?)\b\W{0,4}(d\W{0,2}o\b|dito|[a-z]{2,10}\W{0,2}da[cg]|[a-z]{3,9}r)")
ops, look = [], []
days = [e for e in E if e["type"] == "day"]
if E[0]["type"] == "title" and len(sys.argv) > 2 and sys.argv[2][0] == "1":  # front matter: the first day may sit in it
    days.insert(0, {**E[0], "date": str(D(sys.argv[2]) - dt.timedelta(1)), "front": 1})
for k, e in enumerate(days):
    n = days[k + 1] if k + 1 < len(days) else None
    d = D(e["date"]); nx = D(n["date"]) if n else d + dt.timedelta(20); cur, name = d, e["entry_id"] if e.get("front") else e["date"]
    t0 = e["lines"][0]["t"] + " " + (e["lines"][1]["t"] if len(e["lines"]) > 1 else ""); w = weekday(t0[:45])
    run = [d + dt.timedelta(i) for i in range(0, 12) if d + dt.timedelta(i) < nx]
    if w is not None and not e.get("front") and not any(x.weekday() == w for x in (run if len(re.findall(r"\d+", t0[:30])) > 1 else [d])): look.append("START %s is %s | %s" % (d, "ma di wo do vr za zo".split()[d.weekday()], t0[:70]))
    for i, l in enumerate(e["lines"]):
        if i == 0 or l["m"]: continue
        q = next((x for x in e["lines"][i + 1:] if not x["m"] and len(x["t"]) > 4), None); h = re.sub(r"[^a-z]", "", l["t"].lower())
        if q and 4 < len(h) < 14 and not re.search(r"\d", l["t"]) and len(l["t"]) < 18:  # "Vijtack." above "27. Vertrecken": weekday as a heading, misread
            y = re.match(r"\W*(\d{1,2})(?!\d)", q["t"]); c = y and next((x for x in (cur + dt.timedelta(j) for j in range(1, 20)) if x < nx and x.day == int(y[1])), None)
            if c and SequenceMatcher(None, h, NAMES[c.weekday()]).ratio() > 0.55 and not any(x["t"].startswith(l["t"][:22]) for x in e["lines"][:i]):
                ops.append(["split", name, l["t"][:22], str(c)]); name = str(c); cur = c
                continue
        z = cur + dt.timedelta(1); wx = WDR.match(l["t"]); wn = re.sub(r"[^a-z]", "", (wx[0] if wx else "").lower())
        if not wx and nx <= z + dt.timedelta(3):  # "1a„e Donderdagh": the number misread
            wx = re.match(WDR.pattern.replace("(?i)", r"(?i)(?:\d\W)?\S{1,7}\s+(?:d\W{0,2}[oes]\W{1,4})?", 1), l["t"]); wn = re.sub(r"[^a-z]", "", (wx[0].split()[-1] if wx else "").lower())[:10]
            if wx and re.match(r"[a-z]{4}", l["t"].lower()): wx = None
        if wx and (z.day == 1 or nx <= z + dt.timedelta(3)) and z < nx and SequenceMatcher(None, re.sub("gh?s?$", "ch", wn.replace("aa", "ae").replace("ij", "i")), NAMES[z.weekday()]).ratio() > 0.7:  # "Vrijdag. P„m", "Woensdag. V:o": the first of the month, its sign misread
            ops.append(["split", name, l["t"][:22], str(z)]); name = str(z); cur = z
            continue
        t = l["t"]; m = HEAD.match(t[:60]); f = None if m else FIRST.match(t[:40])
        if f:
            c = next((x for x in (cur + dt.timedelta(j) for j in range(1, 32)) if x < nx and (x.day == 1 if f[1].lower().startswith("p") else (x + dt.timedelta(1)).day == 1)), None)
            good = c
        elif m:
            num = [int(x) for x in re.findall(r"\d{1,2}", re.sub(r"(?<=^\d)\W(?=\d\W*$)", "", m[1].strip()))]
            c = next((x for x in (cur + dt.timedelta(j) for j in range(1, 32)) if x < nx and num and x.day == num[0]), None)
            ww = weekday(t[:60]); last = c and next((x for x in (c + dt.timedelta(j) for j in range(0, 12)) if x.day == num[-1] and x < nx), None)
            good = c and last and (ww == last.weekday() if ww is not None else bool(m[2]) and m[2].lower() != "s")
        else:
            y = re.match(r"\W*(\d{1,2})(?:en|e|n)?\W{1,4}[A-Za-z]{3}", t); z = cur + dt.timedelta(1)
            if y and z < nx and int(y[1]) == z.day and z.day > 3 and not any(x["t"].startswith(t[:22]) for x in e["lines"][:i]): ops.append(["split", name, t[:22], str(z)]); name = str(z); cur = z
            elif y and z < nx and int(y[1]) == z.day and not re.match(r"W*dW+(?:van|na|Jon|d|—|-)", t): look.append("  plain %s..%s ? %s s%d | %s" % (name, n and n["date"], z, l["s"], t[:70]))
            continue
        if not c: continue
        if not good or any(x["t"].startswith(t[:22]) for x in e["lines"][:i]): look.append("  in %s..%s ? %s s%d | %s" % (name, n and n["date"], c, l["s"], t[:70])); continue
        ops.append(["split", name, t[:22], str(c)]); name = str(c); cur = last if m else c
for o in ops: print("cut", o[1], "->", o[3], "|", o[2])
print("\n".join(look))
if ops and "dry" not in sys.argv:
    P = R + "config/edit_days.json"; o = json.load(open(P, encoding="utf-8")); keep = o.get(v, []) + ops; o[v] = ops
    json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try: print(subprocess.run([sys.executable, R + "tools/edit_days.py", v], capture_output=True, text=True, encoding="utf-8").stdout.split("\n")[-2])
    finally: o[v] = keep; json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    E = json.load(open(R + "data/02_parsed_entries/inv%s.json" % v, encoding="utf-8"))
for e in E[:1]:
    if e["type"] == "title": print("TITLE", len(e["lines"]), [l["t"][:50] for l in e["lines"] if HEAD.match(l["t"][:60])][:4])
p = None
for e in E:
    if e["type"] != "day": continue
    d = D(e["date"]); L = re.findall(r"\d{1,2}", e["lines"][0]["t"][:40])
    if p and (d - p[0]).days > 1 and not (len(p[1]) > 1 or (d - p[0]).days < 5): print("GAP %s -> %s" % (p[0], d))
    p = (d, L)
