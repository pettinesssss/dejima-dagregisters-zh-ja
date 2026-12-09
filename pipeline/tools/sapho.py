"""Sapho / Safo / Saso of the junks is 乍浦 (the port of Nanking, says 1744-02-09).  usage: sapho.py 149-158 [write]"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); a, b = (sys.argv[1].split("-") * 2)[:2]; W = "write" in sys.argv; N = r"（((?:[Vv]an )?[SC]a[fſs]f?o|[Ss]apho|Saffo)）"
c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); t = {}
for e, v, z, j in c.execute("select entry_id,inv_nr,zh_hant_translation,jp_translation from entries where zh_hant_translation is not null and cast(inv_nr as int) between ? and ?", (int(a), int(b))).fetchall():
    Z = re.sub(r"(?:[薩沙][福坡波佛浦索]|卡福|乍浦|乍普)" + N, r"乍浦（\1）", z); J = re.sub(r"(?:[サカ][ァー]*(?:フォ|ポ|ソ|ホ|フ)[ーゥ]*|乍浦)" + N, r"乍浦（\1）", j or "")
    if (Z, J) != (z, j):
        t[v] = t.get(v, 0) + 1
        if W: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (Z, J, e))
    for m in re.findall(r".{0,8}" + N, Z + J): pass
    for m in re.findall(r"[^。，、]{0,10}(?<!乍浦（)(?:Sapho|Safo|sapho)[^。，]{0,6}", Z + J): print(v, m)
c.commit(); print(t)
