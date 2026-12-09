"""Write data/cutNNN.txt for cut.py from line numbers (days.py / ln.py show them) and run cut.py.
usage: mkcut.py 127 firstdate firstdate-that-stays <<'X'
M 1717-05-12 0=05-12 81=05-23        (M = main diary, L = log kept on Deshima; entry date as it stands now; line=new date)"""
import json, subprocess, sys
sys.stdin.reconfigure(encoding="utf-8"); R = "C:/NTH/dejima-dagregisters-pipeline/"; v, a, b = sys.argv[1:4]
E = {e["date"]: e for e in json.load(open(R + "data/02_parsed_entries/inv%s.json" % v, encoding="utf-8")) if e["date"]}
o = []
for r in sys.stdin.read().strip().split("\n"):
    k, d, *q = r.split()
    for x in q:
        i, n = x.split("="); l = E[d]["lines"][int(i)]; assert not l["m"], (d, i)
        o.append(("L " if k == "L" else "") + n + " " + l["t"].strip()[:40])
open(R + "data/cut%s.txt" % v, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
subprocess.run([sys.executable, R + "tools/cut.py", v, a, b], input="\n".join(o).encode("utf-8"))
