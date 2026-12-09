"""One wording for goods and bodies named in several ways; run by vol_c.sh.  usage: unify.py 122 123 ..."""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
U = [  # (pattern in the Dutch or None, [(zh from, to)], [(jp from, to)])
    (r"(?i)bar[ou]+s", [("(?:婆羅洲|巴羅斯|婆律)(?=龍腦)", "巴魯斯")], [("(?:ボルネオ|バロス|バルス)(?:産|の)?[竜龍]脳", "バルス産竜脳")]),
    (None, [("(?<!東)(?:印度|印尼)最高(?:政府|政廳)|荷屬東印度最高政[廳府]", "東印度最高政府")], [("(?<!東)インド最高政府", "東インド最高政府")]),
]
c = db()
for v in sys.argv[1:]:
    n = 0
    for e, r, z, j in c.execute("select entry_id,coalesce(corrected_dutch,''),zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
        a, b = z or "", j or ""
        for rx, Z, J in U:
            if rx is None or re.search(rx, r):
                for x, y in Z: a = re.sub(x, y, a)
                for x, y in J: b = re.sub(x, y, b)
        if (a, b) != (z or "", j or ""): n += 1; c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a if z else z, b if j else j, e))
    c.commit(); print("unify", v, n)
