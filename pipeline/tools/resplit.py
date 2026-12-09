"""Put right the dates of entries and give bracketed days ("11 to 13: niets voorgevallen") an entry of their own. One change a line on stdin; dates are always the OLD ones, line numbers those of ll.py before the run.
D 1748-01-06 1748-01-13        new date (the number in the heading line is changed too)
S 1747-11-10 5 1747-11-13      lines from 5 on (to the next S of that entry, or to the marginal notes) become a new entry
usage: resplit.py 158 < data/resplit158.txt"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8"); sys.stdin.reconfigure(encoding="utf-8"); v = sys.argv[1]; p = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % v
D = json.load(open(p, encoding="utf-8")); E = {e["date"]: e for e in D}; new, S = {}, {}
for l in sys.stdin.read().split("\n"):
    q = l.split()
    if not q: continue
    if q[0] == "D": new[q[1]] = q[2]; assert q[1] in E, q
    else: S.setdefault(q[1], []).append((int(q[2]), q[3])); assert q[1] in E, q
ids = {e["entry_id"] for e in D}; out = []
for e in D:
    d = e["date"]; out.append(e); L = e["lines"]; cut = sorted(S.get(d, [])) if d else []
    if d in new:
        e["date"] = new[d]; L[0]["t"] = re.sub(r"^(\S+dag )\d+(=e d=o)$", lambda m: m[1] + str(int(new[d][8:])) + m[2], L[0]["t"])
    n = next((i for i, l in enumerate(L) if l["m"]), len(L)); 
    for k, (a, x) in enumerate(cut):
        b = cut[k + 1][0] if k + 1 < len(cut) else n; assert a < b <= n, (d, a, b); s = L[a]["s"]
        c = next(i for i in range(1, 99) if "inv%s_s%04d_%02d" % (v, s, i) not in ids); i = "inv%s_s%04d_%02d" % (v, s, c); ids.add(i)
        out.append({**e, "entry_id": i, "date": x, "date_conf": "eye", "type": "day", "scan_start": s, "scan_end": max(l["s"] for l in L[a:b]), "image_url": re.sub(r"\d{4}$", "%04d" % s, e["image_url"]), "lines": L[a:b]}); print(x, "|", " ¦ ".join(l["t"] for l in L[a:b])[:110])
    if cut: e["lines"] = L[:cut[0][0]] + L[n:]
ds = [e["date"] for e in out if e["date"]]; print(len(out), "dates rising", ds == sorted(ds), [b for a, b in zip(ds, ds[1:]) if b < a], "twice", [a for a, b in zip(ds, ds[1:]) if a == b])
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
