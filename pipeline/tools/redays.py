"""re-split a stretch of data/invNNN_raw_cut.json by its weekday headings (in place, before mksp/recut).  usage: redays.py 185 1774 12-02 12-10 12-01 [write]
  FROM..TO raw entry dates (MM-DD), START = the day before the first day. Uses the heading rules of tools/mksp.py. Claude 2026-12-05"""
import copy, json, re, sys, datetime as dt
v, yr, a, b, st = sys.argv[1:6]; w = "write" in sys.argv; R = "C:/NTH/dejima-dagregisters-pipeline/"
code = open(R + "tools/mksp.py", encoding="utf-8").read(); code = code[:code.index("def rng")]
sys.argv = [sys.argv[0], v, yr, a, b, st, a, b, st]; g = {}; exec(code, g)
D = json.load(open(R + "data/inv%s_raw_cut.json" % v, encoding="utf-8")); Y = yr + "-"
idx = [k for k, e in enumerate(D) if e["date"] and Y + a <= e["date"] <= Y + b]; ents = [D[k] for k in idx]; src = {e["date"]: e for e in ents}
days = g["days_of"](ents, st); drop = {(x.split()[1].split(":")[0], int(x.split()[1].split(":")[1])): (x.split(" ", 2)[2] if x.count(" ") >= 2 else None) for x in g["eq"]}
W = ["Maendag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]; new = []
for c, xs in days:
    L = []
    for d, i, s, m in sorted(xs, key=lambda x: (x[3], x[0], x[1])):
        k = (d[5:], i); l = dict(src[d]["lines"][i])
        if k in drop:
            if drop[k] is None: continue
            l["t"] = drop[k]
        L.append(l)
    e0 = src[sorted(xs)[0][0]] if xs else ents[0]; s0 = min(x[2] for x in xs) if xs else e0["scan_start"]
    e = dict(copy.deepcopy(e0), date=str(c), date_conf="eye", type="day", scan_start=s0, scan_end=max([x[2] for x in xs] or [s0]), entry_id=e0["entry_id"] if e0["entry_id"] not in {x["entry_id"] for x in new} else e0["entry_id"] + "_%s" % str(c)[5:].replace("-", ""))
    e["lines"] = [dict(t="%s %d=e d=o" % (W[c.weekday()], c.day), m=False, s=s0)] + L
    new.append(e); print(c, W[c.weekday()], len(L), "|", " / ".join(l["t"] for l in L if not l["m"])[:100])
ids = [e["entry_id"] for e in new]; assert len(ids) == len(set(ids)), ids
if w:
    D[idx[0]:idx[-1] + 1] = new; json.dump(D, open(R + "data/inv%s_raw_cut.json" % v, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("written", len(new), "entries for", len(idx))
