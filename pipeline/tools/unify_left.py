"""Hand list: the last warehouse spellings ships.py could not catch (no quote, no suffix).  usage: unify_left.py [write]   (Claude 2026-12-08)"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite")
# (vol, zh pairs, jp pairs)
R = [("117", [("上庫房「多恩」", "荊棘倉庫的上庫房")], []),
     ("133", [("在萊利打開", "在百合倉庫打開"), ("在萊利和多恩挑選", "在百合倉庫和荊棘倉庫挑選")], []),
     ("138", [("交出莉莉及荊棘倉庫", "交出百合倉庫及荊棘倉庫"), ("從莉莉、多倫及其他倉庫", "從百合倉庫、荊棘倉庫及其他倉庫")], []),
     ("139", [("堆放在多倫和百合倉庫", "堆放在荊棘倉庫和百合倉庫")], [])]
n = 0
for v, zp, jp in R:
    for e, d, z, j in c.execute("select entry_id,normalized_date,zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
        a, b = z or "", j or ""
        for x, y in zp: a = a.replace(x, y)
        for x, y in jp: b = b.replace(x, y)
        if (a, b) != (z or "", j or ""):
            n += 1; print(v, d, e)
            if "write" in sys.argv: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
c.commit(); print(n, "entries")
