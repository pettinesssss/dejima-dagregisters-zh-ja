"""Run stage 1 (corrections) or stage 2 (translation) over the pending entries of one inventory.
usage: python run_stage.py s1|s2 068 [--only id,id] [--limit packs] [--words 1800] [--redo]
       python run_stage.py s1|s2 068 --batch      submit all pending packs as one Batch API job (half price) and wait for it
Packs = consecutive entries up to --words source words. Finished entries are skipped, so a broken run can be restarted.
A submitted job is remembered in data/03_batches/<stage>-<inv>.job: running --batch again picks it up instead of paying twice."""
import argparse, hashlib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from common import ROOT, LOCK, MODEL, batch_body, batch_done, db, gemini, glossary_text, parse, run_batch, tidy, usd
import pick_terms

S = lambda **p: {"type": "object", "properties": p, "required": list(p)}
A = lambda x: {"type": "array", "items": x}
STR, INT = {"type": "string"}, {"type": "integer"}
SCHEMA = {
    "s1": S(entries=A(S(entry_id=STR, corrections=A(S(line=INT, **{"from": STR}, to=STR, reason=STR)), illegible=A(S(line=INT, text=STR)),
                        model_date=STR, quality=INT, persons=A(S(as_written=STR, role=STR))))),
    "s2": S(entries=A(S(entry_id=STR, zh_hant_translation=STR, jp_translation=STR,
                        new_entities=A(S(dutch=STR, zh_hant=STR, jp=STR, type=STR))))),
}


def system(stage, pack=None):
    """stage 2 with a pack: only the glossary rows that can occur in it (pick_terms.py); without: the whole table, for the version and the copy kept"""
    if stage == "s2" and pack:
        return (ROOT / "config/prompt_stage2_zh_jp.md").read_text(encoding="utf-8") + pick_terms.text(chr(10).join(e["marked"] for e in pack))
    if stage == "s1":
        return (ROOT / "config/prompt_stage1_corrections.md").read_text(encoding="utf-8")
    return (ROOT / "config/prompt_stage2_zh_jp.md").read_text(encoding="utf-8") + glossary_text()


def numbered(text, margin):
    return "\n".join("%d%s: %s" % (i, "M" if i in margin else "", l) for i, l in enumerate(text.split("\n"), 1))


_second = {}


def second(inv):
    """tools/sol_numbers.py: lines with amounts, read once more from the scan by another model -> {entry_id: {line: text}}"""
    if inv not in _second:
        f = ROOT / "data/05_sol" / ("inv" + inv) / "readings.json"
        _second[inv] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return _second[inv]


def user(stage, pack):
    items = []
    for e in pack:
        it = {"entry_id": e["entry_id"], "kind": {"day": "日記", "list": "貨單", "title": "卷首"}[e["type"]], "date": e["normalized_date"] or ""}
        it["text"] = numbered(e["raw_htr"], set(json.loads(e["margin_lines"]))) if stage == "s1" else e["marked"]
        if stage == "s1" and e["entry_id"] in second(e["inv_nr"]):
            it["second_reading"] = second(e["inv_nr"])[e["entry_id"]]
        items.append(it)
    return ("請校對下面這些條目：\n" if stage == "s1" else "請翻譯下面這些條目：\n") + json.dumps({"entries": items}, ensure_ascii=False, indent=1)


def apply_corrections(raw, corr):
    """-> corrected text, marked text (new⟦old⟧) for stage 2, list of corrections that could not be applied (0 or >1 hits in the line)."""
    lines, bad, done = raw.split("\n"), [], []
    for c in corr:
        k, a, b = c["line"] - 1, c["from"], c["to"]
        if not a or a == b or not 0 <= k < len(lines) or lines[k].count(a) != 1:
            if a != b:
                bad.append(c)
            continue
        p = lines[k].index(a)
        done.append((k, p, p + len(a), b, c))
    cl, ml = lines[:], lines[:]
    last = {}
    for k, p, q, b, c in sorted(done, key=lambda x: (x[0], -x[1], -x[2])):
        if q > last.get(k, 10 ** 9):  # overlaps one already applied
            bad.append(c)
            continue
        last[k] = p
        old = lines[k][p:q]
        cl[k] = cl[k][:p] + b + cl[k][q:]
        ml[k] = ml[k][:p] + b + "⟦" + old + "⟧" + ml[k][q:]
    return "\n".join(cl), "\n".join(ml), bad


def marked(e):
    m = set(json.loads(e["margin_lines"]))
    c, t, _ = apply_corrections(e["raw_htr"], json.loads(e["corrections"] or "[]"))
    ill = {x["text"] for x in json.loads(e["illegible"] or "[]")}
    n, c, t, out = (e["corrected_dutch"] or c).split("\n"), c.split("\n"), t.split("\n"), []
    for op, i, j, p, q in SequenceMatcher(None, c, n, autojunk=False).get_opcodes():  # lines edited in corrected_dutch after stage 1 (numbers read by eye) win
        for k in range(p, q):
            o = min(i + k - p, max(i, j - 1), len(c) - 1)
            out.append(("〔頁邊〕" if o + 1 in m else "") + (t[o] if op == "equal" else n[k]))
    return "\n".join(out) + ("\n（讀不通的片段：%s）" % "；".join(ill) if ill else "")


def make_packs(rows, words):
    packs, cur, n = [], [], 0
    for e in rows:
        w = len(e["raw_htr"].split())
        if cur and (n + w > words or e["type"] != cur[-1]["type"] or e["seq"] != cur[-1]["seq"] + 1):
            packs.append(cur)
            cur, n = [], 0
        cur.append(e)
        n += w
    return packs + ([cur] if cur else [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["s1", "s2"]); ap.add_argument("inv")
    ap.add_argument("--only", default=""); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--words", type=int, default=1800); ap.add_argument("--redo", action="store_true"); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--batch", action="store_true")
    a = ap.parse_args()
    c = db()
    want = {"s1": "pending", "s2": "s1_done"}[a.stage]
    rows = [dict(r) for r in c.execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq", (a.inv,))]
    only = set(filter(None, a.only.split(",")))
    rows = [r for r in rows if (r["entry_id"] in only if only else (a.redo or r["status"] == want))]
    if a.stage == "s2":
        for r in rows:
            r["marked"] = marked(r)
    sysp = system(a.stage)
    ver = a.stage + "-" + hashlib.sha1(sysp.encode()).hexdigest()[:8]
    (ROOT / "data/03_batches" / (ver + ".md")).write_text(sysp, encoding="utf-8")
    packs = make_packs(rows, a.words)
    packs = packs[:a.limit] if a.limit else packs
    print("%s prompt %s: %d entries in %d packs" % (a.stage, ver, sum(map(len, packs)), len(packs)), flush=True)
    tot = [0, 0, 0]

    def one(pack):
        try:
            js, info = gemini(system(a.stage, pack), user(a.stage, pack), SCHEMA[a.stage])
        except Exception as ex:
            print(pack[0]["entry_id"], "FAILED", str(ex)[:200], flush=True)
            return
        store(pack, js, info)

    def store(pack, js, info, batch=None, ver=ver):
        pid = pack[0]["entry_id"] + "+%d" % len(pack)
        # batch replies are not forced into the schema: optional lists may be missing, an entry without its main fields counts as missing
        need = {"s1": ("corrections",), "s2": ("zh_hant_translation", "jp_translation")}[a.stage]
        L = js if isinstance(js, list) else (js or {}).get("entries", [])
        for x in L:  # seen once: the Chinese text came back under the key "text"
            if isinstance(x, dict) and a.stage == "s2" and "jp_translation" in x and "zh_hant_translation" not in x and isinstance(x.get("text"), str):
                x["zh_hant_translation"] = x["text"]
        dflt = {"corrections": [], "illegible": [], "persons": [], "new_entities": [], "model_date": "", "quality": 4}
        got = {x["entry_id"]: {**dflt, **x} for x in L if isinstance(x, dict) and x.get("entry_id") and all(isinstance(x.get(k), (str, list)) for k in need)}
        for x in got.values():
            x["corrections"] = [k for k in x["corrections"] if isinstance(k, dict) and all(f in k for f in ("line", "from", "to")) and str(k["line"]).isdigit()]
            for k in x["corrections"]:
                k["line"] = int(k["line"]); k.setdefault("reason", "")
            x["persons"] = [k for k in x["persons"] if isinstance(k, dict) and "as_written" in k]
            for k in x["persons"]:
                k.setdefault("role", "")
            x["illegible"] = [k for k in x["illegible"] if isinstance(k, dict) and "text" in k]
        miss = [e["entry_id"] for e in pack if e["entry_id"] not in got]
        res = "ok" if js and not miss else "bad_json:%s" % info["finish"] if not js else "missing:%d" % len(miss)
        with LOCK:
            c.execute("INSERT INTO runs(batch_id,pack_id,stage,model,prompt_version,entry_ids,raw_response,result,input_tokens,cached_tokens,output_tokens,seconds)"
                      " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (batch, pid, a.stage, MODEL, ver, json.dumps([e["entry_id"] for e in pack]), info["text"], res,
                                                         info["in"], info["cached"], info["out"], info["secs"]))
            for e in pack:
                x = got.get(e["entry_id"])
                if not x:
                    continue
                if a.stage == "s1":
                    cor, _, bad = apply_corrections(e["raw_htr"], x["corrections"])
                    good = [k for k in x["corrections"] if k not in bad and k["from"] != k["to"]]
                    c.execute("UPDATE entries SET corrections=?,unmatched=?,illegible=?,corrected_dutch=?,htr_quality_score=?,persons=?,model_date=?,"
                              "status='s1_done',updated_at=CURRENT_TIMESTAMP WHERE entry_id=?",
                              (json.dumps(good, ensure_ascii=False), json.dumps(bad, ensure_ascii=False), json.dumps(x["illegible"], ensure_ascii=False),
                               cor, x["quality"], json.dumps(x["persons"], ensure_ascii=False), x["model_date"], e["entry_id"]))
                else:
                    c.execute("UPDATE entries SET zh_hant_translation=?,jp_translation=?,new_entities=?,status='s2_done',qa_flags='[]',"
                              "updated_at=CURRENT_TIMESTAMP WHERE entry_id=?",
                              (*tidy(x["zh_hant_translation"], x["jp_translation"]), json.dumps(x["new_entities"], ensure_ascii=False), e["entry_id"]))
            c.commit()
            for k, f in enumerate(("in", "cached", "out")):
                tot[k] += info[f]
        print(pid, res, "%ds in=%d cached=%d out=%d" % (info["secs"], info["in"], info["cached"], info["out"]), flush=True)

    if a.batch:
        job = ROOT / "data/03_batches" / ("%s-%s.job" % (a.stage, a.inv))
        meta, res, name, secs = run_batch(job, lambda: ("%s-%s" % (a.stage, a.inv), {str(k): batch_body(system(a.stage, p), user(a.stage, p), SCHEMA[a.stage]) for k, p in enumerate(packs)},
                                                        {"ver": ver, "packs": [[e["entry_id"] for e in p] for p in packs]}))
        if not name:
            return
        c.execute("DELETE FROM runs WHERE batch_id=?", (name,))  # a collection that broke off half-way is redone
        byid = {r["entry_id"]: dict(r) for r in c.execute("SELECT * FROM entries WHERE inv_nr=?", (a.inv,))}
        for k, r in res.items():
            store([byid[i] for i in meta["packs"][int(k)] if i in byid], *parse(r), name, meta["ver"])
        batch_done(job, name)
        print("batch %s: %d of %d packs answered, %.0f min; in=%d cached=%d out=%d  USD %.3f (half price)" % (
            name, len(res), len(meta["packs"]), secs / 60, *tot, usd(MODEL, *tot, True)))
        return

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, packs))
    print("total in=%d cached=%d out=%d  USD %.3f" % (*tot, usd(MODEL, *tot, False)))


if __name__ == "__main__":
    main()
