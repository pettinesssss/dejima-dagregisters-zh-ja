import json,re,sys
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
M=r"jan|feb|maert|maart|apr|maij|meij|junij|julij|aug|sept|oct|nov|dec"
for e,n in zip(E,E[1:]+[None]):
    for i,l in enumerate(e["lines"]):
        if i==0 or l["m"]: continue
        t=l["t"]
        if re.match(r"\W*(\w{1,12}\W+){0,2}\d{1,3}\W[^a-z]{0,20}(d\W{0,3}[oe]|di[t]{1,2}|d\b)",t[:40],re.I) or re.match(r"(?i)\W*(%s|primo|p\W?r?\W?mo|ult|adij)"%M,t) or re.match(r"\W*\d{1,2}\W{0,3}( en| tot| \d|\.)",t) and n and not re.match(r"\W*\d+\W*(catt|stx|p:|picol|st)",t,re.I):
            print(e["date"],"->",n and n["date"],l["s"],i,"|",t[:80])
