"""Rebuild a stretch of a volume from line numbers (ln_dump.py shows them): travel dates that skip weeks and the log kept on Deshima in one go.  Reads data/invNNN_raw_cut.json (copy of the parsed json right after cutlook/headonly).
usage: recut.py 170 spec.txt step1 | (group.py 170 < data/gr170.txt) | recut.py 170 spec.txt step2
spec:  FROM 1760-03-26 TO 1760-05-30            entries that are taken apart (both included)
       04-02 03-26:1-8                          new entry of the main diary: date, source date:lines (text or margin lines; , joins ranges); heading is made
       04-07..04-09 03-31:0-8 | text / text     bracketed days with the text read from the manuscript (then the ranges only give scan and margins)
       L 03-02 ...                              the same for the log kept on Deshima
       = 03-27:2 new text                       replaces a line (empty = drop it; "a // b" = two lines)"""
import copy, datetime as dt, json, re, sys
sys.stdout.reconfigure(encoding="utf-8"); v, sp, step = sys.argv[1:4]; R = "C:/NTH/dejima-dagregisters-pipeline/"
D = json.load(open(R + "data/inv%s_raw_cut.json" % v, encoding="utf-8")); P = R + "data/02_parsed_entries/inv%s.json" % v
W = ["Maendag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]; M = "Januarij Februarij Maart April Maij Junij Julij Augustus September October November December".split()
S = [l.rstrip("\n") for l in open(sp, encoding="utf-8") if l.strip() and l[0] != "#"]; _, a, _, b = S[0].split(); y = a[:5]
src = {e["date"]: copy.deepcopy(e) for e in D if e["date"] and a <= e["date"] <= b}; T = [(d, i) for d in src for i in range(len(src[d]["lines"]))]; used = set(); new = []; drop = set()
for l in S[1:]:
    if l[0] == "=":
        m = re.match(r"= (\S+):(\d+) ?(.*)", l); k = src[y + m[1]]["lines"][int(m[2])]; k["t"] = m[3]
        if not m[3]: drop.add((y + m[1], int(m[2])))
for l in S[1:]:
    if l[0] == "=": continue
    h, _, t = l.partition(" | "); q = h.split(); log = q[0] == "L"; q = q[1:] if log else q; d1, _, d2 = q[0].partition(".."); d2 = d2 or d1; L = []
    for r in " ".join(q[1:]).replace(",", " ").split():
        d, _, z = r.partition(":"); n = len(src[y + d]["lines"]); z = z or "0-%d" % (n - 1); i, _, j = z.partition("-"); j = j or i
        for k in range(int(i), int(j) + 1):
            assert (y + d, k) not in used, (l, k); used.add((y + d, k))
            if (y + d, k) not in drop: L += [dict(src[y + d]["lines"][k], t=x) for x in src[y + d]["lines"][k]["t"].split(" // ")]
    A, B = dt.date.fromisoformat(y + d1), dt.date.fromisoformat(y + d2); f = lambda x: "%d" % x.day + (" " + M[x.month - 1] if A.month != B.month else "")
    s0 = L[0]["s"]; X = [x for x in L if not x["m"]]; N = [x for x in L if x["m"]]
    if A != B: head = ("%s, %s: %s, %s" if (B - A).days == 1 else "%s tot %s: %s tot %s") % (f(A), f(B), W[A.weekday()], W[B.weekday()])
    else: head = "%s %d=e d=o" % (W[A.weekday()], A.day)
    if t: X = [dict(t=w, m=False, s=s0) for w in t.split(" / ")]
    if A != B: X[0] = dict(X[0], t=head + ": " + X[0]["t"])
    else: X = [dict(t=head, m=False, s=s0)] + X
    e = src[next(iter(src))]; new.append((log, {**e, "date": str(B), "date_conf": "eye", "type": "day", "scan_start": s0, "scan_end": max(x["s"] for x in L), "image_url": re.sub(r"\d{4}$", "%04d" % s0, e["image_url"]), "lines": X + N}))
left = [x for x in T if x not in used and x not in drop]
if left: print("NOT USED:"); [print(" ", d, i, "M|" if src[d]["lines"][i]["m"] else "", src[d]["lines"][i]["t"]) for d, i in left]
E = [e for e in D if not (e["date"] and a <= e["date"] <= b)] if step == "step1" else json.load(open(P, encoding="utf-8")); ids = {e["entry_id"] for e in E}
pos = next(i for i, e in enumerate(E) if e["date"] and e["date"] > b) if step == "step1" else max(i for i, e in enumerate(E) if e["date"] == new[[n[0] for n in new].index(True) - 1][1]["date"]) + 1
out = []
for log, e in new:
    if log != (step == "step2"): continue
    c = next(i for i in range(1, 99) if "inv%s_s%04d_%02d" % (v, e["scan_start"], i) not in ids); e["entry_id"] = "inv%s_s%04d_%02d" % (v, e["scan_start"], c); ids.add(e["entry_id"]); out.append(e)
    print(e["date"], "LOG" if log else "   ", e["entry_id"], len(e["lines"]), " ¦ ".join(x["t"] for x in e["lines"][:3])[:110])
E[pos:pos] = out
json.dump(E, open(P if step == "step2" else R + "data/inv%s_before_join.json" % v, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if step == "step2":
    Q = R + "config/absence_log.json"; o = json.load(open(Q, encoding="utf-8")); o[v] = [e["entry_id"] for e in out]; json.dump(o, open(Q, "w", encoding="utf-8"), indent=1)
