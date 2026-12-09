"""Persons whose characters are not settled -> packs for Neon (agy) to look up. Our present reading is NOT shown, so agreement means something.
usage: names_pack.py OUT_PREFIX size first-spelling;first-spelling;...     or     names_pack.py OUT_PREFIX size all"""
import json, re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db, glossary
OPEN = re.compile("待核|要確認|未詳|待考|記憶|按讀音")
rows = []
for a, z, j, n in glossary():
    V = [v.strip() for v in re.sub(r"[`※]", "", a).split(" / ") if v.strip()]
    rows.append((V, z, j, n))
pick = sys.argv[3]; size = int(sys.argv[2])
import glob, os
done = {x["first_spelling"] for f in glob.glob("C:/NTH/dejima-dagregisters-pipeline/data/names_check/*_key.json") if not f.replace(chr(92), "/").endswith("/" + sys.argv[1] + "_key.json") for x in json.load(open(f, encoding="utf-8")).values()}  # asked before
if os.environ.get("ASKED") == "only": done = {x for x in {r[0][0] for r in rows}} - done  # ASKED=only: just the ones asked before (second opinion)
if pick == "all":
    R = [r for r in rows if OPEN.search(r[1] + r[2] + r[3]) or re.fullmatch(r"[A-Za-z' .\-:é]+", r[1])]; R = [r for r in R if r[0][0] not in done]
else:
    W = [p.strip() for p in pick.split(";") if p.strip()]; by = {r[0][0]: r for r in rows}; R = [by[w] for w in W]
E = db().execute("select entry_id, normalized_date d, coalesce(corrected_dutch,raw_htr) t from entries where normalized_date is not null order by normalized_date").fetchall()
E2 = db().execute("select normalized_date d, coalesce(corrected_dutch,raw_htr,'') t, coalesce(raw_htr,'') r, coalesce(zh_hant_translation,'') z from entries where normalized_date is not null order by normalized_date").fetchall() if os.environ.get("FALLBACK") else []
items, key = [], {}
for k, (V, z, j, n) in enumerate(R, 1):
    P = re.compile(r"(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(re.escape(v) for v in sorted(V, key=len, reverse=True) if len(v) > 3))
    H = []
    for e in E:
        m = P.search(e["t"])
        if m: H.append((e["d"], re.sub(r"\s+", " ", e["t"][max(0, m.start() - 160):m.end() + 160])))
    if not H and os.environ.get("FALLBACK"):  # case, line breaks, the first reading, then the translation that carries the name
        P2 = re.compile("|".join(r"\s+".join(map(re.escape, v.split())) for v in sorted(V, key=len, reverse=True) if len(v) > 3), re.I)
        z0 = re.sub(r"（.*?）", "", z)
        for e in E2:
            m = P2.search(e["t"]) or P2.search(e["r"])
            if m: t = e["t"] if P2.search(e["t"]) else e["r"]; H.append((e["d"], re.sub(r"\s+", " ", t[max(0, m.start() - 160):m.end() + 160])))
            elif len(z0) >= 2 and re.search(r"[一-龥]{2}", z0) and z0 in e["z"]: H.append((e["d"], "（譯文寫作「%s」的條目，荷蘭語原文全段）" % z0 + re.sub(r"\s+", " ", e["t"])[:700]))
    if not H: print("no hits", V[0]); continue
    q = [H[0]] + ([H[len(H) // 2]] if len(H) > 2 else []) + ([H[-1]] if len(H) > 1 else [])
    NQ = int(os.environ.get("NQ", "0"))
    if NQ and len(H) > 3: q = [H[round(i * (len(H) - 1) / (NQ - 1))] for i in range(NQ)] if len(H) > NQ else H
    items.append({"id": k, "spellings": V[:8], "entries": len(H), "first": H[0][0], "last": H[-1][0], "quotes": [{"date": d, "dutch": t} for d, t in q]})
    key[k] = {"first_spelling": V[0], "zh": z, "jp": j, "note": n}
D = "C:/NTH/dejima-dagregisters-pipeline/data/names_check/"
for i in range(0, len(items), size):
    json.dump(items[i:i + size], open(D + "%s_%02d.json" % (sys.argv[1], i // size + 1), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(key, open(D + sys.argv[1] + "_key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items")
