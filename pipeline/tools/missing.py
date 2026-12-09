"""Days without an entry, and what might stand inside the entry before.  usage: missing.py 100 1686-11-05 1687-10-25"""
import json, sys, subprocess, datetime as D
sys.stdout.reconfigure(encoding="utf-8")
E = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8"))
S = [e["date"] for e in E if e["date"]]; a, b = map(D.date.fromisoformat, sys.argv[2:4])
M = [str(a + D.timedelta(i)) for i in range((b - a).days + 1) if str(a + D.timedelta(i)) not in S]
B = sorted({max([s for s in S if s < m], default=S[0]) for m in M})
print(len(E), "entries; missing", len(M), M if len(M) < 60 else M[:60])
for x in B[:60]: print(subprocess.run([sys.executable, "C:/NTH/dejima-dagregisters-pipeline/tools/gapsee.py", sys.argv[1], x], capture_output=True).stdout.decode().rstrip())
print("long", [(e["date"], len(e["lines"])) for e in E if len(e["lines"]) > 90])
