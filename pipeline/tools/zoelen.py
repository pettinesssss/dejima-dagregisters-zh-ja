"""the fluit Zoelen (1701-1710) is not the older ship Zuijlen; one spelling.  usage: zoelen.py 118 119"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
c = db()
for v in sys.argv[1:]:
    n = 0
    for e, z, j in c.execute("select entry_id,zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
        if not z or not j: continue
        a = re.sub("(?:澤伊倫|澤倫|蘇倫|佐倫|祖倫)(?=號|（Z)", "祖倫", z); a = re.sub("「? ?[ZS]oelen ?號」? ?", "祖倫號", a).replace("祖倫號（Zuijlen）", "祖倫號（Zoelen）")
        b = re.sub("ザイレン|スーレン|ゾーレン|ズーレン", "ズーレン", j); b = re.sub("「?[ZS]oelen ?号」?", "ズーレン号", b).replace("（Zuijlen）", "（Zoelen）")
        if (a, b) != (z, j): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e)); n += 1
    c.commit(); print(v, n)
