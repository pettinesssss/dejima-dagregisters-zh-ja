import json,sys
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
for e in E: print(e["date"] or e["type"],e["scan_start"],len(e["lines"]),"|"," / ".join(l["t"][:38] for l in e["lines"][:2]))
