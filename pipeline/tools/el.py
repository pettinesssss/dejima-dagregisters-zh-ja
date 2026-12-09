"""entries of a volume in one line each (date, scan, lines, first words). usage: python tools/el.py 111 [from-date to-date]; one-line quiet days are put together"""
import json,sys
sys.stdout.reconfigure(encoding="utf-8"); d=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
a,b=(sys.argv[2:4]+["0","9"])[:2] if len(sys.argv)>3 else ("0","9"); buf=[]
for e in d:
    t=e["date"] or ""
    if t and not a<=t<=b: continue
    print(t[2:].replace("-",""),"s%d"%e["scan_start"],len(e["lines"]),e["lines"][0]["t"][:34],sep=" ",end=" ¦ " if len(e["lines"])<40 else "\n")
