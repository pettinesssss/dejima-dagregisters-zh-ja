"""signs the machine misread that are still in the translations, and places the model gave up on. usage: leftover.py 086 ..."""
import sys,re
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
R=re.compile(r"\d ?[GCEO@](?![a-zA-Z])|(?<![a-zA-Z])[GCEOƒ@] ?\d|原文作|不清|判読不能|判読困難|不明瞭|難以辨|無法辨|[?？]{2}|\[|\bi?ts\b")
for v in sys.argv[1:]:
    for e in db().execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq",(v,)):
        for k in ("zh_hant_translation","jp_translation"):
            t=re.sub(r"\s+"," ",e[k] or "")
            for m in R.finditer(t): print(v,e["normalized_date"] or e["entry_id"],k[:2],"|",t[max(0,m.start()-28):m.end()+22])
