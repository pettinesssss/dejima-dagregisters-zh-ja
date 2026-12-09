"""Characters in the Japanese text that are not Japanese (not in cp932), and a kanji stuck between katakana."""
import sys,re,collections
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
OK=set("àáâäèéêëíïóôöúüñçÀÉß½¼¾–—’‘“”ƒ£ū")
for r in db().execute("select inv_nr v,normalized_date d,entry_id i,jp_translation j from entries where jp_translation is not null order by inv_nr,seq"):
    for m in re.finditer(r"[ァ-ヶー][佩維爾斯特德羅蘭克巴尼拉][ァ-ヶー]|[^\x00-\x7f]",r["j"]):
        s=m[0]
        if len(s)==1:
            if s in OK: continue
            try: s.encode("cp932"); continue
            except UnicodeEncodeError: pass
        print(r["v"],r["d"] or r["i"],s,"|",r["j"][max(0,m.start()-8):m.end()+8].replace("\n"," "))
