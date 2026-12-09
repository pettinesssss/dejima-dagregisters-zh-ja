"""Try of the agy (Hydrogen) way: 2 packs of stage 1 and 2 of stage 2 of volume 129, compared with what Gemini made of them; nothing is stored in `entries`. usage: NTH_AGY=1 agy_try.py 249  (Claude 2026-12-06)"""
import json, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import *
import run_stage as rs
c = db(); v = sys.argv[1]; rows = [dict(r) for r in c.execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq", (v,))]
for r in rows: r["marked"] = rs.marked(r)
packs = rs.make_packs([r for r in rows if r["type"] == "day"], 1800)[5:7]; st = ("s1", "s2")
job = ROOT / "data/03_batches/try-agy.job"
m, res, name, secs = run_batch(job, lambda: ("try", {"%s-%d" % (s, k): batch_body(rs.system(s, p), rs.user(s, p), rs.SCHEMA[s]) for s in st for k, p in enumerate(packs)}, {}))
tot = 0
c.execute("delete from runs where batch_id=?", (name,))
for k, r in sorted(res.items()):
    js, i = parse(r); s, p = k.split("-"); p = packs[int(p)]; a = usd(MODEL, i["in"], i["cached"], i["out"], True); tot += a
    c.execute("INSERT INTO runs(batch_id,pack_id,stage,model,prompt_version,raw_response,result,input_tokens,cached_tokens,output_tokens,seconds) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (name, "try-" + k, "try", MODEL, "try", i["text"], i["finish"], i["in"], i["cached"], i["out"], 0))
    got = {x["entry_id"]: x for x in (js or {}).get("entries", [])}
    print("##", k, i["finish"], "in %d cached %d out %d USD %.4f" % (i["in"], i["cached"], i["out"], a), "entries %d of %d" % (len(set(got) & {e["entry_id"] for e in p}), len(p)))
    for e in p:
        x = got.get(e["entry_id"])
        if not x: print("  missing", e["entry_id"]); continue
        if s == "s1":
            old = json.loads(e["corrections"]); bad = rs.apply_corrections(e["raw_htr"], x["corrections"])[2]
            f = lambda L: {(q["line"], q["from"], q["to"]) for q in L}
            print("  ", e["entry_id"], "corrections gpt %d gemini %d same %d not applicable %d illegible %d/%d" % (len(x["corrections"]), len(old), len(f(old) & f(x["corrections"])), len(bad), len(x["illegible"]), len(json.loads(e["illegible"] or "[]"))))
c.commit(); batch_done(job, name); print("USD %.3f, %.0f min" % (tot, secs / 60))
