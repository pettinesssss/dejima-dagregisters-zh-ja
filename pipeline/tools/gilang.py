"""gielems / gilangs / gelangs (one Chinese crepe) as 縐紗 / 縮緬, the word of the Japanese edition.  usage: gilang.py 163 [write]"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); n = 0
for e, d, o, z, j in c.execute("select entry_id,normalized_date,corrected_dutch,zh_hant_translation,jp_translation from entries where inv_nr=? and zh_hant_translation is not null", (v,)).fetchall():
    if not re.search(r"(?i)\bg[h]?[ieyj]{1,3}l[aei]+(?:ng|m)h?s?\b", o or ""): continue
    G = r"(?:（[Gg][a-z]+）)?"
    a = re.sub(r"(?:吉朗|吉蘭|基蘭|蓋倫|蓋朗|基朗|吉倫)(?:布|絲織品|絲綢|綢)?" + G + r"|手鐲", "縐紗", z); b = re.sub(r"(?:ギ|ゲ|ジ)ー?(?:ラン|レム|ラム)グ?ス?(?:布|織物|織|絹)?" + G + r"|腕輪", "縮緬", j or "")
    if (a, b) != (z, j):
        n += 1; print(d, z.count("縐紗"), a.count("縐紗"), (j or "").count("縮緬"), b.count("縮緬"))
        if sys.argv[2:] == ["write"]: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
c.commit(); print(n, "entries")
