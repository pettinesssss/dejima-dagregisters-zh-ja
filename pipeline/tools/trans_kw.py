"""where a pattern occurs in the translations. usage: trans_kw.py 086[,087] regex [zh|jp|nl|all] [width]"""
import sys,re
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
w=sys.argv[3] if len(sys.argv)>3 else "all"; n=int(sys.argv[4]) if len(sys.argv)>4 else 25
C={"zh":"zh_hant_translation","jp":"jp_translation","nl":"corrected_dutch"}
for v in sys.argv[1].split(","):
    for e in db().execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq",(v,)):
        for k,c in C.items():
            if 0: continue
            t=re.sub(r"\s+"," ",e[c] or "")
            for m in re.finditer(sys.argv[2],t): print(v,e["normalized_date"],k,"|",t[max(0,m.start()-n):m.end()+n])
