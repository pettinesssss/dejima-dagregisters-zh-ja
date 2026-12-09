"""Second reading of the lines with amounts: GPT Sol reads them from the scans (sol_lines.py), run_stage.py s1 gives the readings to the correcting model.
Run after load_db.py, before stage 1. usage: sol_numbers.py 090 [count] [effort]     "count" only counts the lines
-> data/05_sol/inv090/readings.json {entry_id: {line number: reading}}"""
import json, re, sys
sys.path[:0] = ["C:/NTH/dejima-dagregisters-pipeline/src", "C:/NTH/dejima-dagregisters-pipeline/tools"]
sys.stdout.reconfigure(encoding="utf-8")
from common import db
from layout import parse, WD
import sol_lines
v = sys.argv[1]; ONLY = next((a[5:].split(",") for a in sys.argv[2:] if a.startswith("only=")), None)  # only=entry,entry: these entries again
PLAIN = re.compile(r"(?<![\w.:,½¼¾])\d{1,2}(?:\W{0,3}(?:en|[aâà]|of|off)\W{1,3}\d{1,2})*[.,:]?\s+(?!(?:duij|duys|duis|hond|tai|tay|teij|teyl|thay|maas|maes|mase|maze|cond|pico|pica|cat|coub|coeb|koub|kob|guld|gul|real|rea|rijx|ton|schuij|stuij|itse|mas\b))[a-z]{4,}", re.I)  # "3 Joncquen"
DATE = re.compile(r"\b\d{1,2}\W{0,3}(?:en|e|r)?\W{0,4}(?:d\W{0,3}o|do|dito|deser|passado|passato|voorleden)\b|\b1[67]\d\d\b|\b\d{1,2}\W{0,4}[ue][uij]?[iyj]?re?n\b|\b%s\W{1,4}\d{1,2}\b" % WD, re.I)


def wanted(t):
    return bool(re.search(r"\d", PLAIN.sub(" ", DATE.sub(" ", t))))


JUNK = re.compile(r"[ij]on[ckq]|wan[ck]+[ao]n|son[ck]+en|[sh]onc?q", re.I); NUMB = re.compile(r"\W*\d{1,3}(?!\d)")
ROW = re.compile(r"(?i)^[^a-z]*(?:(?:d\W{0,3}os?|_\W{0,3}os?|stx|stux)\b[^a-z]*)*(?:(?:van|na|naar|nae|uijt)\b[^a-z]*)?[a-z]{4,11}(?:[^a-z]+(?:en|ende))?[^a-z]*$")
PLACE = re.compile(r"(?i)ho[ck]+\w?\W?si|nan[ck]?\w?q?[uiv]|^\W*(?:.*\W)?ca[mn]{2,3}[oa]n|canton|nep+ha|ni[mn]po|limpo|s[iu]am|zia[mn]|batavia|coo?[ts]+ch|c[ho]+[ou]t?ch|chin[scj]|chin+i|pot+ho|f[ou]eda|tonc?q|cambod|taij|tac?kas|[ae]ijmuij|quinam|malac")


def in_list(T, k):  # a row of a list of junks whose number was not transcribed (it stands apart at the left)
    r = lambda x: bool(ROW.match(x) and PLACE.search(x))
    q = lambda x: len(x) < 45 and bool(PLACE.search(x)) and bool(NUMB.match(x))
    return r(T[k]) and not NUMB.match(T[k]) and bool(JUNK.search(" ".join(T))) and sum(r(x) or q(x) for x in T[max(0, k - 3):k] + T[k + 1:k + 4]) >= 2


import os; q = "C:/NTH/dejima-dagregisters-pipeline/data/reread/%s/out" % v; REREAD = {f[:4] for f in os.listdir(q)} if os.path.isdir(q) else set()
jobs, key, cache, rows = [], [], {}, set()
for e in db().execute("select entry_id i, type y, scan_start a, scan_end b, raw_htr r from entries where inv_nr=? order by seq", (v,)):
    if ONLY and e["i"] not in ONLY: continue
    T = e["r"].split("\n")
    for k, t in enumerate(T, 1):
        row = e["y"] != "title" and in_list(T, k - 1)
        if e["y"] == "title" or not row and not wanted(re.sub(r"^\W*\d{1,2}\W{0,3}(?:en|e|r)?\b", "", t) if k == 1 else t) or len(t) < 4: continue
        hit = None
        for n in range(e["a"], e["b"] + 1):
            if n not in cache: cache[n] = parse("C:/NTH/dejima-dagregisters-pipeline/data/01_raw_htr/inv%s/NL-HaNA_1.04.21_%d_%04d.xml" % (v, int(v), n))
            W, H, L = cache[n]
            hit = next(((v, "%04d" % n, l, W) for l in L if t in l["t"]), None)
            if hit: break
        if hit and hit[1] in REREAD: continue  # read by Claude, its line positions are artificial
        if hit and row:
            l, W = hit[2], hit[3]
            near = [x["x0"] for x in cache[int(hit[1])][2] if abs(x["y"] - l["y"]) < 0.08 * W and l["x0"] - 0.16 * W < x["x0"] <= l["x0"] and NUMB.match(x["t"])]
            hit = (*hit[:2], {**l, "x0": min([l["x0"] - 0.08 * W] + [x - 0.01 * W for x in near]), "x1": l["x1"] + 0.03 * W}, W)
        if hit: jobs.append(hit); key.append((e["i"], k, t)); rows.add(len(key) - 1) if row else None
print(v, len(jobs), "lines", flush=True)
if "count" in sys.argv:
    [print("  ", k[2]) for k in key[:60]]; sys.exit()
R = sol_lines.read(jobs, "inv" + v + ("_again" if ONLY else ""), next((a for a in sys.argv[2:] if a in ("low", "medium", "high")), "medium"), workers=5)
out, same = {}, 0
c = db(); put = 0  # the lost number of a list row goes straight into the raw text
for i in sorted(rows & set(R)):
    m = re.match(r"\W*(\d{1,3})(?!\d)", R[i]); eid, k, t = key[i]
    if not m: continue
    T = c.execute("select raw_htr from entries where entry_id=?", (eid,)).fetchone()[0].split("\n")
    if T[k - 1] == t: T[k - 1] = m[1] + ". " + t; c.execute("update entries set raw_htr=? where entry_id=?", ("\n".join(T), eid)); put += 1
c.commit(); print("list rows", len(rows), "numbers put in", put)
NUM = lambda t: re.sub(r"[^\dTƒ{}½¼¾]", "", t)
for i, (eid, k, t) in enumerate(key):
    if i not in R: continue
    if NUM(R[i]) == NUM(t): same += 1; continue
    out.setdefault(eid, {})[k] = R[i]
P = sol_lines.ROOT / ("inv" + v) / "readings.json"
if ONLY: out = {**json.loads(P.read_text(encoding="utf-8")), **out}
P.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("answered", len(R), "of", len(jobs), "; same numbers", same, "; different", sum(map(len, out.values())))
