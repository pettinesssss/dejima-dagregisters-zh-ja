"""Lines for ops.py that make one entry out of some days (it gets the last date).  usage: joins.py 152 "1741-11-24 25|1741-12-31 1742-01-01|..." ; further ops lines on stdin are added; writes data/opsNNN.txt and runs ops.py"""
import subprocess, sys
v, r = sys.argv[1:3]; o = []
for q in filter(None, r.split("|")):
    a, *x = q.split(); m = a[:8]; y = []
    for i in x: i = m + i if len(i) == 2 else a[:5] + i if len(i) == 5 else i; m = i[:8]; y.append(i)
    x = y
    o += ["join %s %s" % (a, i) for i in x] + ["date %s %s" % (a, x[-1])]
t = "\n".join(o + ([] if sys.stdin.isatty() else [l for l in sys.stdin.buffer.read().decode("utf-8").split("\n") if l.strip()])) + "\n"
R = "C:/NTH/dejima-dagregisters-pipeline/"; open(R + "data/ops%s.txt" % v, "w", encoding="utf-8", newline="\n").write(t)
subprocess.run([sys.executable, R + "tools/ops.py", v], input=t.encode("utf-8"))
