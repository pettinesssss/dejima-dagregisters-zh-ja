"""every amount of money in the Chinese translation with a little context. usage: money.py 086"""
import sys,re
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
R=re.compile(r"(?:\d[\d., ]*(?:又 ?[\d/]+ |[¼½¾] ?)?(?:萬)? ?(?:兩|盾|錢|貫)(?: ?\d+ ?(?:錢|分|斯圖伊弗|便尼))*)")
for e in db().execute("SELECT * FROM entries WHERE inv_nr=? AND type!='list' ORDER BY seq",(sys.argv[1],)):
    t=re.sub(r"\s+"," ",e["zh_hant_translation"] or ""); o=[]
    for m in R.finditer(t): o.append(t[max(0,m.start()-9):m.end()+6])
    if o: print(e["normalized_date"]or e["entry_id"]," / ".join(o))
