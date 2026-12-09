"""lines that look like the start of a day. usage: days.py 127 1717-05-12 1717-05-24"""
import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
for e in E:
    if e["date"] and sys.argv[2]<=e["date"]<=sys.argv[3]:
        print("==",e["date"],len(e["lines"]))
        for i,x in enumerate(e["lines"]):
            t=x["t"]
            if not x["m"] and (i==0 or re.search(r"(?i)^\W*(p=?m|p=?r|ult|prim|aant|aent|dag)|^.{0,3}(sond|maan|maen|ding|dins|dijns|woen|dond|vrij|vrid|sat|zat)|^.{0,9}\b(d=o|d„o|dito|d:o|_=o|d'o|_„o|do|d' ?o|e\. ?o)\b|^\W{0,3}\d{1,2}\W{1,3}",t)): print(i,x["s"],t[:60])
