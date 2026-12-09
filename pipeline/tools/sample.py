"""N random day entries of one volume, Dutch + Chinese. usage: sample.py 086 [n] [seed]"""
import sys,random
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
v=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 6; random.seed(int(sys.argv[3]) if len(sys.argv)>3 else 8689)
R=[r for r in db().execute("select * from entries where inv_nr=? and type='day' and zh_hant_translation is not null order by seq",(v,)) if 500<len(r["raw_htr"])<2600]
for r in sorted(random.sample(R,n),key=lambda r:r["seq"]):
    print("=====",v,r["normalized_date"],r["entry_id"]); print(" ".join(r["corrected_dutch"].split())); print("--zh",r["zh_hant_translation"]); 
