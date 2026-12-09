"""gilang spellings gilang.py's pattern misses (gilange, gilan, girlang, gilans, pelang, gilandsrode): those entries by hand.  usage: gilang_left.py [write]   (Claude 2026-12-08)"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); n = 0
E = [("147", "1737-04-03"), ("150", "1740-05-26"), ("151", "1741-03-17"), ("152", "1742-05-08"), ("154", "1744-07-08"), ("157", "1747-03-23")]
for v, d in E:
    for e, z, j in c.execute("select entry_id,zh_hant_translation,jp_translation from entries where inv_nr=? and normalized_date=?", (v, d)).fetchall():
        a = re.sub(r"(?:吉蘭|吉朗|基蘭)(?:布|絲織品|絲綢|綢)?", "縐紗", (z or "").replace("gilandsrode", "紅縐紗（gilandsrode）"))
        b = re.sub(r"ギラン(?:グ)?(?:布|織物)?", "縮緬", (j or "").replace("ギランスローデ（gilandsrode）", "赤縮緬（gilandsrode）"))
        if (a, b) != (z, j):
            n += 1; print(v, d, e, a.count("縐紗") - (z or "").count("縐紗"), b.count("縮緬") - (j or "").count("縮緬"))
            if "write" in sys.argv: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
c.commit(); print(n, "entries")
