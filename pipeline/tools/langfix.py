"""Entries whose Japanese column is Chinese (hardly any kana) or the other way round go back to "s1_done", so that stage 2 does them again. Run between the two runs of stage 2. usage: langfix.py 092"""
import re, sys; sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db(); K = lambda t: len(re.findall("[ぁ-ん]", t or "")); H = lambda t: len(re.findall("[ぁ-んァ-ヶ一-鿿]", t or ""))
for e in c.execute("select entry_id i, normalized_date d, zh_hant_translation z, jp_translation j from entries where inv_nr=? and status!='s1_done'", (sys.argv[1],)).fetchall():
    if H(e["j"]) > 40 and K(e["j"]) < 0.12 * H(e["j"]) and K(re.sub(r"\d+日.{0,3}[月火水木金土日]曜日?", "", e["j"])) < 0.12 * H(re.sub(r"\d+日.{0,3}[月火水木金土日]曜日?", "", e["j"])) and "die " in " ".join(r[0] for r in c.execute("select lower(corrected_dutch) from entries where entry_id=?", (e["i"],))) + " " or K(e["z"]) > 12:
        print("again", sys.argv[1], e["d"], K(e["j"]), H(e["j"]), K(e["z"])); c.execute("update entries set status='s1_done' where entry_id=?", (e["i"],))
c.commit()
