"""One line per volume: text length, cost, entries to check, Sol's findings, all per 100,000 characters.  usage: compare.py 127 128 129 130 132"""
import json, sys, collections
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db, usd, ROOT
c = db()
for v in sys.argv[1:]:
    R = c.execute("select length(raw_htr), qa_flags, length(zh_hant_translation), illegible, status from entries where inv_nr=?", (v,)).fetchall()
    L = sum(r[0] for r in R); F = collections.Counter(x if isinstance(x, str) else str(x) for r in R for x in json.loads(r[1] or "[]"))
    cost = collections.defaultdict(float)
    for m, s, i, k, o, b in c.execute("select model, stage, input_tokens, cached_tokens, output_tokens, batch_id from runs where (entry_ids like ? or pack_id like ?) and stage<>'try'", ("%inv" + v + "_%",) * 2): cost[s] += usd(m, i, k, o, b)
    S = json.load(open(ROOT / "data/05_sol" / ("review%s.json" % v), encoding="utf-8")); T = collections.Counter(f["type"] for f in S)
    q = 1e5 / L
    print(v, "entries", len(R), "chars", L, "zh", sum(r[2] or 0 for r in R), "| USD", {k: round(x, 2) for k, x in cost.items()}, "per100k %.2f" % (sum(cost.values()) * q), "| need check", sum(bool(json.loads(r[1] or "[]")) for r in R), "per100k %.1f" % (q * sum(bool(json.loads(r[1] or "[]")) for r in R)),
          "| Sol", len(S), "sure3", sum((f.get("sure") or 0) >= 3 for f in S), "sure2+", sum((f.get("sure") or 0) >= 2 for f in S), "per100k %.1f" % (len(S) * q), dict(T))
