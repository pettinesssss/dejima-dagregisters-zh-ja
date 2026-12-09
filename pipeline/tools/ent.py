"""print entries of data/02_parsed_entries. usage: ent.py 079 1666-05-27[:from[:to]] ..."""
import json,sys
sys.stdout.reconfigure(encoding="utf-8")
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
for a in sys.argv[2:]:
    d,*r=a.split(":"); a0=int(r[0]) if r else 0; b0=int(r[1]) if len(r)>1 else 999
    for e in E:
        if e["date"]==d or e["entry_id"].endswith(d):
            print("==",d,e["entry_id"])
            for i,l in enumerate(e["lines"]):
                if a0<=i<=b0: print("  ",l["s"],i,"M" if l["m"] else " ",l["t"][:95])
