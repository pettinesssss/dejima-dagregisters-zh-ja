"""lines of entries with numbers. usage: python tools/ln.py 110 1697-05-02 1697-05-09:100-200 ...   (add h at the end of a date = only lines that look like a day heading, e.g. 1697-05-02h)"""
import json,re,sys
sys.stdout.reconfigure(encoding="utf-8"); d=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
for a in sys.argv[2:]:
    q,_,r=a.partition(":"); h=q.endswith("h"); q=q.rstrip("h"); x,y=map(int,r.split("-")) if r else (0,9999)
    for e in d:
        if e["date"]!=q: continue
        print("==",q,e["entry_id"],len(e["lines"]))
        for i,l in enumerate(e["lines"]):
            if l["m"] or not x<=i<=y: continue
            if h and not re.search(r"(?i)^\W*(\d{1,2}|p=?m|p=?r|ult|prim)\W|^.{0,8}(sond|maan|maen|ding|dins|woen|dond|vrij|vrid|sat|zat)|\b(d=o|d„o|dito|d:o|do)\b",l["t"]): continue
            print(i,l["s"],l["t"][:88])
