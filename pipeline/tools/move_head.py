"""First lines of an entry belong to the day before (a list cut at "1 d:o van Canton"). usage: move_head.py ENTRY raw_lines zh_lines jp_lines"""
import json, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db(); e, kr, kz, kj = sys.argv[1], *map(int, sys.argv[2:5])
b = dict(c.execute("select * from entries where entry_id=?", (e,)).fetchone())
a = dict(c.execute("select * from entries where inv_nr=? and seq=?", (b["inv_nr"], b["seq"] - 1)).fetchone())
for f, k in (("raw_htr", kr), ("corrected_dutch", kr), ("zh_hant_translation", kz), ("jp_translation", kj)):
    if not b[f]: continue
    L, P = b[f].split("\n"), a[f].split("\n")
    i = next((i for i, l in enumerate(P) if l.startswith(("〔頁邊批註", "〔欄外注記"))), len(P))
    a[f], b[f] = "\n".join(P[:i] + L[:k] + P[i:]), "\n".join(L[k:])
m = json.loads(b["margin_lines"] or "[]")
if m: b["margin_lines"] = json.dumps([x - kr if isinstance(x, int) else x for x in m])
for x in (a, b):
    c.execute("update entries set raw_htr=?,corrected_dutch=?,zh_hant_translation=?,jp_translation=?,margin_lines=? where entry_id=?", [x[f] for f in ("raw_htr", "corrected_dutch", "zh_hant_translation", "jp_translation", "margin_lines", "entry_id")])
c.commit(); print(a["entry_id"], "...", a["zh_hant_translation"][-160:].replace("\n", " / ")); print(b["entry_id"], b["margin_lines"], b["raw_htr"][:50].replace("\n", " / "), "|", b["zh_hant_translation"][:40], "|", b["jp_translation"][:30])
