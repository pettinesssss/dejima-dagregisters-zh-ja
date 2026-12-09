"""Line edits BEFORE group.py, so the line numbers of the first dump stay good: data/bjNNN.txt -> data/inv NNN _before_join.json (copy kept once in data/invNNN_before_bj.json; runs again from that copy).
bj lines:  1764-07-15:7 new text      ("a // b" = two lines, empty = drop)      1764-07-15 M margin note      > 1764-10-19 1764-10-18:4-5,7   (these lines become a day of their own, or go to the end of that day when it exists)      usage: bjfix.py 174      dump: bjfix.py 174 dump 1764-06-02 1764-10-24"""
import copy, json, os, re, shutil, sys
sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; R = "C:/NTH/dejima-dagregisters-pipeline/data/"; P = R + "inv%s_before_join.json" % v; Q = R + "inv%s_before_bj.json" % v
if not os.path.exists(Q): shutil.copy(P, Q)
D = json.load(open(Q, encoding="utf-8")); E = {e["date"]: e for e in D if e["date"]}
if sys.argv[2:3] == ["dump"]:
    for d in sorted(x for x in E if sys.argv[3] <= x <= sys.argv[4]): print("##", d, E[d]["entry_id"][7:]); print(" ¦ ".join("%d%s %s" % (i, " M|" if l["m"] else "", l["t"]) for i, l in enumerate(E[d]["lines"])))
    sys.exit()
W = ["Maendag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]; mv = []
m0 = next(l for e in D for l in e["lines"] if l["m"]); n = 0
for r in open(R + "bj%s.txt" % v, encoding="utf-8").read().split("\n"):
    if not r.strip() or r[0] == "#": continue
    if r[0] == ">": mv.append(r.split()[1:]); continue
    q = re.match(r"(\d{4}-\d\d-\d\d)(?::(\d+)| (M)) ?(.*)", r); e = E[q[1]]; n += 1
    if q[3]: e["lines"].append(dict(copy.deepcopy(m0), t=q[4], s=e["scan_end"]))
    else: e["lines"][int(q[2])]["t"] = q[4]
import datetime as dt
for d, src in mv:
    f, k = src.split(":"); e = E[f]; K = [i for z in k.split(",") for i in range(int(z.split("-")[0]), int(z.split("-")[-1]) + 1)]; L = [e["lines"][i] for i in K]; e["lines"] = [l for i, l in enumerate(e["lines"]) if i not in K]; x = dt.date.fromisoformat(d)
    if d in E: g = E[d]; g["lines"] += L; g["scan_end"] = max(g["scan_end"], L[-1]["s"]); print("moved to", d, len(L)); continue
    c = next(i for i in range(1, 99) if not any(z["entry_id"] == "inv%s_s%04d_%02d" % (v, L[0]["s"], i) for z in D)); g = {**copy.deepcopy(e), "date": d, "entry_id": "inv%s_s%04d_%02d" % (v, L[0]["s"], c), "scan_start": L[0]["s"], "scan_end": L[-1]["s"], "lines": [dict(L[0], m=False, t="%s %d=e d=o" % (W[x.weekday()], x.day))] + L}
    D.insert(D.index(e) + 1, g); print("new day", d, g["entry_id"], [l["t"] for l in g["lines"]])
for e in D: e["lines"] = [dict(copy.deepcopy(l), t=x) for l in e["lines"] for x in l["t"].split(" // ") if x.strip()]
json.dump(D, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("edits", n)
