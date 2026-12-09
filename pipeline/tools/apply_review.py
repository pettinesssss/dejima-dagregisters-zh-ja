"""Findings of sol_review.py -> translations. Claude decides finding by finding; the decisions are kept in config/review/NNN.json, so this can be run again (after a re-translation too).
usage: apply_review.py 089 list [from-to] [all]   compact list with numbers (default: only findings that can be applied; "all" also the others)
       apply_review.py 089 no=3,4,10-12 [sure=2] [yes=24]  take every applicable finding with sure >= the given value, except these numbers
       apply_review.py 089                        apply what was decided before"""
import json, os, re, sys
from pathlib import Path
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from common import db
R = Path("C:/NTH/dejima-dagregisters-pipeline")
v, A = sys.argv[1], sys.argv[2:]
F = json.loads((R / "data/05_sol" / ("review%s.json" % v)).read_text(encoding="utf-8"))
ok = lambda f, k: bool(f.get(k) and f.get(k).strip() and f.get(k + "_fix") and f["found"][k == "jp"] and f[k] != f[k + "_fix"])
nums = lambda t: {n for p in t.split(",") if p for n in range(int(p.split("-")[0]), int(p.split("-")[-1]) + 1)}
if "list" in A:
    rg = next((a for a in A if re.fullmatch(r"\d+-\d+", a)), "0-99999"); a, b = map(int, rg.split("-"))
    for i, f in enumerate(F):
        if a <= i <= b and ("all" in A or ok(f, "zh") or ok(f, "jp")):
            print("%d %s %s%s | %s" % (i, (f["date"] or "")[2:], f["type"][:4], f.get("sure"), re.sub(r"\s+", " ", f.get("nl") or "")))
            if ok(f, "zh"): print("   Z %s => %s" % (f["zh"], f["zh_fix"]))
            if ok(f, "jp"): print("   J %s => %s" % (f["jp"], f["jp_fix"]))
            print("   ", f.get("why"))
    sys.exit()
P = R / "config/review" / (v + ".json"); P.parent.mkdir(exist_ok=True)
opt = dict(a.split("=") for a in A if "=" in a)
if opt:
    no, lo = nums(opt.get("no", "")), int(opt.get("sure", 2))
    P.write_text(json.dumps([{k: f.get(k) for k in ("id", "date", "type", "nl", "why")} | {k: f[k] for q in ("zh", "jp") if ok(f, q) for k in (q, q + "_fix")}
                             for i, f in enumerate(F) if i not in no and (f.get("sure", 0) >= lo or i in nums(opt.get("yes", ""))) and (ok(f, "zh") or ok(f, "jp"))], ensure_ascii=False, indent=1), encoding="utf-8")
c, n, miss = db(), 0, []
for f in json.loads(P.read_text(encoding="utf-8")):
    if os.environ.get("ONLY") and f["id"] not in os.environ["ONLY"]: continue
    for k, col in (("zh", "zh_hant_translation"), ("jp", "jp_translation")):
        if k not in f: continue
        t = c.execute("select %s from entries where entry_id=?" % col, (f["id"],)).fetchone()[0] or ""
        if f[k + "_fix"] in t and (f[k] not in f[k + "_fix"] or t.count(f[k]) <= t.count(f[k + "_fix"])) and f[k] not in t.replace(f[k + "_fix"], ""): continue
        if t.count(f[k]) != 1 and not (t.count(f[k]) > 1 and (len(f[k]) > 7 or 1 < len(f[k]) and (t.count(f[k]) < 5 or len(f[k]) > 2) and f[k] not in f[k + "_fix"])): miss.append((f["date"], k, t.count(f[k]), f[k], f[k + "_fix"])); continue
        c.execute("update entries set %s=? where entry_id=?" % col, (t.replace(f[k], f[k + "_fix"]), f["id"])); n += 1
c.commit()
print(v, "changed", n, "not applied", len(miss)); [print("  ", m) for m in miss]
