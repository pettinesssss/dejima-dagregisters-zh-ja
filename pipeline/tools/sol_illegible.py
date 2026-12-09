"""After stage 1, before stage 2: the lines the correcting model called illegible are read once more from the scan by GPT Sol. A reading that looks like
the transcription (likeness of the letters at least 0.6) replaces the line as a correction; the others stay illegible. Costs no OpenAI money.
usage: sol_illegible.py 132 [count] [dry] [show]"""
import json, os, re, sys
sys.path[:0] = ["C:/NTH/dejima-dagregisters-pipeline/src", "C:/NTH/dejima-dagregisters-pipeline/tools"]
sys.stdout.reconfigure(encoding="utf-8")
from common import db
from layout import parse
import sol_lines
v = sys.argv[1]; R0 = "C:/NTH/dejima-dagregisters-pipeline/data/"
q = R0 + "reread/%s/out" % v; REREAD = {f[:4] for f in os.listdir(q)} if os.path.isdir(q) else set()
c = db(); jobs, key, cache, lost = [], [], {}, 0
for e in c.execute("select entry_id i, scan_start a, scan_end b, raw_htr r, illegible g from entries where inv_nr=? and type<>'title' and illegible not in ('', '[]') order by seq", (v,)):
    T = e["r"].split("\n")
    for k in sorted({int(x["line"]) for x in json.loads(e["g"]) if str(x.get("line", "")).isdigit()}):
        if not 1 <= k <= len(T) or len(T[k - 1]) < 4: continue
        hit = None
        for n in range(e["a"], e["b"] + 1):
            if "%04d" % n in REREAD: continue
            if n not in cache: cache[n] = parse(R0 + "01_raw_htr/inv%s/NL-HaNA_1.04.21_%d_%04d.xml" % (v, int(v), n))
            W, H, L = cache[n]
            hit = next(((v, "%04d" % n, l, W) for l in L if T[k - 1] in l["t"]), None)
            if hit: break
        if hit: jobs.append(hit); key.append((e["i"], k))
        else: lost += 1
print(v, len(jobs), "lines in", len({i for i, _ in key}), "entries; not found or reread by Claude:", lost, flush=True)
if "count" in sys.argv or not jobs: sys.exit()
R = sol_lines.read(jobs, "inv" + v + "_ill" + next((a[2:] for a in sys.argv if a.startswith("t=")), ""), "medium", workers=5)
from difflib import SequenceMatcher
from run_stage import apply_corrections
N = lambda t: re.sub(r"[^a-z0-9]", "", t.lower().replace("ij", "y"))
per, n, kept = {}, 0, 0
for i, (eid, k) in enumerate(key):
    if i in R: per.setdefault(eid, {})[k] = R[i].strip()
for eid, d in per.items():
    raw, cor, ill = c.execute("select raw_htr, corrections, illegible from entries where entry_id=?", (eid,)).fetchone()
    T, cor, ill, done = raw.split("\n"), json.loads(cor or "[]"), json.loads(ill or "[]"), set()
    for k, t in d.items():
        a, b = N(T[k - 1]), N(t)
        if len(b) >= 3 and (SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6) and not t.count("?") > 2: done.add(k); n += 1
        else: kept += 1
        if "show" in sys.argv: print("+" if k in done else "-", "%.2f" % SequenceMatcher(None, a, b, autojunk=False).ratio(), T[k - 1], " => ", t)
    cor = [x for x in cor if int(x["line"]) not in done] + [{"line": k, "from": T[k - 1], "to": d[k], "reason": "GPT Sol 看原圖重讀"} for k in sorted(done) if T[k - 1] != d[k]]
    ill = [x for x in ill if not (str(x.get("line", "")).isdigit() and int(x["line"]) in done)]
    if "dry" not in sys.argv and done:
        W = lambda z: json.dumps(z, ensure_ascii=False)
        c.execute("update entries set corrections=?, illegible=?, corrected_dutch=?, status='s1_done' where entry_id=?", (W(cor), W(ill), apply_corrections(raw, cor)[0], eid))
c.commit(); print("read", len(R), "of", len(jobs), "; put into the Dutch", n, "; not alike, left as illegible", kept, "; entries", len(per))
