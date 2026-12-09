"""Exam for GPT Sol: lines of volumes 82-89 whose reading Claude settled from the manuscript (the Dutch corrections in patch_review_085/089.py)."""
import sys, re, ast
sys.path[:0] = ["C:/NTH/dejima-dagregisters-pipeline/src", "C:/NTH/dejima-dagregisters-pipeline/tools"]
sys.stdout.reconfigure(encoding="utf-8")
import common
from difflib import SequenceMatcher
from layout import parse
import sol_lines
c = common.db()
T = []


for f in ("085", "089"):  # only the rep(...) calls with literal arguments
    for n in ast.walk(ast.parse(open("C:/NTH/dejima-dagregisters-pipeline/tools/patch_review_%s.py" % f, encoding="utf-8").read())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "rep" and len(n.args) == 5:
            try: v, d, _, _, pd = (ast.literal_eval(a) for a in n.args)
            except ValueError: continue
            T.extend((v, d, a, b) for a, b in pd)
jobs, key, seen = [], [], set()
for v, d, a, b in T:
    r = c.execute("select scan_start s,scan_end e from entries where inv_nr=? and (normalized_date=? or entry_id=?)", (v, d, d)).fetchone()
    if not r or not b or len(a) < 5: continue
    part = max(a.split("\n"), key=len).strip()
    best = (0, None)
    for n in range(r["s"], r["e"] + 1):
        x = "C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%d_%04d.xml" % (v, int(v), n)
        try: W, H, L = parse(x)
        except Exception: continue
        for l in L:
            q = 2 if part in l["t"] else sum(m.size for m in SequenceMatcher(None, part, l["t"]).get_matching_blocks() if m.size > 2) / len(part)
            if q > best[0]: best = (q, (v, "%04d" % n, l, W))
    if best[0] < 0.75 or (v, best[1][1], best[1][2]["y"], best[1][2]["x0"]) in seen: print("no line", v, d, a[:40]); continue
    seen.add((v, best[1][1], best[1][2]["y"], best[1][2]["x0"]))
    jobs.append(best[1]); key.append((v, d, a, b))
print(len(jobs), "lines")
R = sol_lines.read(jobs, "exam", *sys.argv[1:2])
for i, (j, k) in enumerate(zip(jobs, key)):
    print("\n%d  %s %s scan %s" % (i, k[0], k[1], j[1]), "\n  HTR ", j[2]["t"], "\n  SOL ", R.get(i), "\n  MINE", repr(k[2]), "->", repr(k[3]))
