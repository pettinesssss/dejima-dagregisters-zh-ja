"""Cut a stretch of a volume again by hand (nested Deshima log of the court journey etc.).
usage: python tools/cut.py 109 1696-04-24 1696-05-11 <<'X'     (first date, first date that stays)
04-24 Dingsdagh. 24          date | start of the line
L 02-17 17=' d=o vrijdagh    L = entry of the log kept on Deshima in the chief's absence -> config/absence_log.json (build_exports.py marks these)
Run once, after split.sh; a copy of the state before it is kept in data/invNNN_before_cut.json."""
import json, re, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.stdin.reconfigure(encoding="utf-8")
R = Path("C:/NTH/dejima-dagregisters-pipeline"); v, a, b = sys.argv[1:4]; P = R / f"data/02_parsed_entries/inv{v}.json"; E = json.loads(P.read_text(encoding="utf-8"))
A = next(i for i, e in enumerate(E) if e["date"] == a); B = next((i for i, e in enumerate(E) if i > A and e["date"] == b), len(E))
todo = []
for t in sys.stdin.read().split("\n"):
    if t.strip(): m = re.match(r"(L )?(?:(\d{4})-)?(\d\d-\d\d) (.+)", t); todo.append(((m[2] or a[:4]) + "-" + m[3], m[4], bool(m[1])))
main = [(l, i) for i in range(A, B) for l in E[i]["lines"] if not l["m"]]; notes = [(l, i) for i in range(A, B) for l in E[i]["lines"] if l["m"]]
new, k = [], 0
for l, i in main:
    if k < len(todo) and l["t"].startswith(todo[k][1]): new.append({"d": todo[k][0], "log": todo[k][2], "L": [], "src": set()}); k += 1
    if not new: sys.exit("first heading must be the first line: " + l["t"])
    new[-1]["L"].append(l); new[-1]["src"].add(i)
if k < len(todo): sys.exit("NOT FOUND (or out of order): %s" % (todo[k],))
for l, i in notes:
    C = [n for n in new if i in n["src"] and any(x["s"] == l["s"] for x in n["L"])] or [n for n in new if any(x["s"] == l["s"] for x in n["L"])] or [new[-1]]
    y = l.get("y"); C[0]["L"].append(l)
ids = {e["entry_id"] for e in E[:A] + E[B:]}; out, log = [], []
for n in new:
    s = n["L"][0]["s"]; c = next(i for i in range(1, 99) if f"inv{v}_s{s:04d}_{i:02d}" not in ids); d = f"inv{v}_s{s:04d}_{c:02d}"; ids.add(d)
    out.append({**E[A], "entry_id": d, "date": n["d"], "date_conf": "eye", "type": "day", "scan_start": s, "scan_end": max(l["s"] for l in n["L"]), "image_url": re.sub(r"\d{4}$", "%04d" % s, E[A]["image_url"]), "lines": n["L"]})
    if n["log"]: log.append(d)
    print(n["d"], "LOG" if n["log"] else "   ", s, len(n["L"]), n["L"][0]["t"][:50])
shutil.copy(P, R / f"data/inv{v}_before_cut.json"); E[A:B] = out; P.write_text(json.dumps(E, ensure_ascii=False, indent=1), encoding="utf-8")
if log:
    Q = R / "config/absence_log.json"; o = json.loads(Q.read_text(encoding="utf-8")) if Q.exists() else {}
    o[v] = o.get(v, []) + log; Q.write_text(json.dumps(o, indent=1), encoding="utf-8")
