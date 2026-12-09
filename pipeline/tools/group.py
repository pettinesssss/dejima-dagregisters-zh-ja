"""Make one entry out of bracketed days, with the text read from the manuscript.  stdin: first day | last day | text, / = new line | margins, / = new line (empty = keep what the HTR has; - = none).  A last field "head N" keeps the entry's lines after the first N text lines.  usage: group.py 167 < data/gr167.txt   (reads data/invNNN_before_join.json, writes the parsed json; run again from the start after a change)"""
import copy, datetime as dt, json, re, sys
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; R = "C:/NTH/dejima-dagregisters-pipeline/data/"
D = json.load(open(R + "inv%s_before_join.json" % v, encoding="utf-8")); W = ["Maendag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]
M = "Januarij Februarij Maart April Maij Junij Julij Augustus September October November December".split()
RUN = re.compile(r"[NVBT]an?ga[sz]a\w*\s?\w*\W*(?:A\S* ?\d+\W*)?|Anno \d{4}\W*(?:" + "|".join(M) + r")?|(?:" + "|".join(M) + r")")
for e in D: e["lines"] = [l for l in e["lines"] if not RUN.fullmatch(l["t"].strip())] or e["lines"][:1]
for r in sys.stdin.read().split("\n"):
    if not r.strip() or r[0] == "#": continue
    a, b, t, *x = [q.strip() for q in r.split("|")]; m = x[0] if x else ""; keep = int(x[1].split()[1]) if len(x) > 1 else None
    g = [e for e in D if e["date"] and a <= e["date"] <= b]; assert g, r; f = g[0]; A, B = dt.date.fromisoformat(a), dt.date.fromisoformat(b); n = (B - A).days
    d = lambda q, o=A.month != B.month: "%d" % q.day + (" " + M[q.month - 1] if o else "")
    h = ("%s, %s: %s, %s: " if n == 1 else "%s tot %s: %s tot %s: ") % (d(A), d(B), W[A.weekday()], W[B.weekday()]) if n else "%s %d: " % (W[A.weekday()], A.day)
    L = [l for e in g for l in e["lines"]]; T = [l for l in L if not l["m"]]; K = [l for l in L if l["m"]]
    z = lambda s, o, k: dict(copy.deepcopy(o), t=s, m=k); base = (T or L)[0]; tx = t.split(" / "); tx[0] = h + tx[0]
    if not t and keep is None:  # no text and no "head N": keep the HTR text of all the days, without their headings (232, 234 lost theirs before; Claude 2026-12-06)
        B = [l for e in g for l in e["lines"][1:] if not l["m"] and not re.fullmatch(r"(?i)\W*(tot( en met)?|tit|en|etc|&)\W*", l["t"])]; t = B[0]["t"] if B else ""; tx = [h + t]; keep = len(T); T = T + B[1:]  # "tot en met", "&" dropped too (247)
    f["lines"] = [z(s, base, False) for s in tx] + (T[keep:] if keep is not None else []) + (K if not m else [] if m == "-" else [z(s, (K or L)[0], (K[0]["m"] if K else True)) for s in m.split(" / ")])
    f["date"] = b; f["date_conf"] = "eye"; f["scan_end"] = max(e["scan_end"] for e in g)
    for e in g[1:]: D.remove(e)
    print(a, b, len(g), "next:", T[keep]["t"][:50] if keep is not None and keep < len(T) else "", "| margins kept:", [l["t"][:25] for l in K] if not m else "")
json.dump(D, open(R + "02_parsed_entries/inv%s.json" % v, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
