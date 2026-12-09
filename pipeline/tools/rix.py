"""rijksdaalder: one writing, 里克斯達爾 / ライクスダールダー (the glossary's).  usage: rix.py [write]   (Claude 2026-12-08)
帝國塔勒 and 塔勒 only where the Dutch has the coin (rijx-, rijks-, rds)."""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); n = 0
COIN = re.compile(r"(?i)r[iy][jx]+[cxsk]*\s*-?d|rixd|\brds?\b|rijcks|rijks|ryks")
for e, v, d, o, z, j in c.execute("select entry_id,inv_nr,normalized_date,coalesce(corrected_dutch,raw_htr),zh_hant_translation,jp_translation from entries where zh_hant_translation is not null").fetchall():
    a = re.sub(r"(?:里|賴|萊)克斯達(?:爾德|勒|爾|拉)", "里克斯達爾", z)
    b = re.sub(r"ライクスダール(?:デル|ダー|ダ)?", "ライクスダールダー", j or "")
    if COIN.search(o or ""):
        a = re.sub(r"帝國塔勒|(?<![\u4e00-\u9fff])塔勒(?![\u4e00-\u9fff])|(?<=每)塔勒", "里克斯達爾", a)
        b = re.sub(r"ライヒスターラー|帝国ターラー", "ライクスダールダー", b)
    if (a, b) != (z, j or ""):
        n += 1; print(v, d, e, re.findall(r".{0,6}里克斯達爾.{0,4}", a)[:2])
        if "write" in sys.argv: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
c.commit(); print(n, "entries")
