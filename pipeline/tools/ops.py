"""Add corrections to config/edit_days.json and apply them. usage: ops.py 091 <<'X'  (one per line; the start of the line of text goes last, behind |; a '*' where the text has odd quotes ends the match: only the part before it counts)
split OLDDATE NEWDATE | 1d=o d=o woon      join A B      date OLD NEW      drop DATE | text      title DATE      (first entry without date: use its entry_id)"""
import json, subprocess, sys
P = "C:/NTH/dejima-dagregisters-pipeline/config/edit_days.json"; o = json.load(open(P, encoding="utf-8")); L = []
sys.stdin.reconfigure(encoding="utf-8")
for l in sys.stdin.read().strip().split("\n"):
    a, _, t = l.partition("|"); a = a.split(); t = t.strip().split("*")[0]
    if not a: continue
    L.append([a[0], a[1], t, a[2]] if a[0] == "split" else [a[0], a[1], t] if a[0] == "drop" else a)
o[sys.argv[1]] = o.get(sys.argv[1], []) + L
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# only the new ones now; a fresh ingest gets all of them through edit_days.py
Q = "C:/NTH/dejima-dagregisters-pipeline/tools/edit_days.py"; keep = o[sys.argv[1]]; o[sys.argv[1]] = L
json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
try: subprocess.run([sys.executable, Q, sys.argv[1]])
finally: o[sys.argv[1]] = keep; json.dump(o, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
