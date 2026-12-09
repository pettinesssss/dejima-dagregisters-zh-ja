"""weekday-style diaries: every entry start whose own number/weekday disagrees with its date, and inner lines that look like a date. usage: hidden2.py 079"""
import json,re,sys,datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
R=re.compile(r"(?i)(?:.{0,16}\W)?(?:\d{1,2}|p\W?\w?\W?o|primo|ultimo)\W{0,3}(?:en|n|e|r)?\W{0,3}(?:d[iuo][stl]{1,3}\w{0,2}|d\W?o)\b")
R3=re.compile(r"(?i)\W*[a-z]{0,8}\W{0,2}d[ae][cg]h?h?\b\W*$|\W*[a-z]{3,9}\W{0,2}da[cg]h\b.{0,14}\d")
for e,n in zip(E,E[1:]+[None]):
    if e["date"]:
        d=dt.date.fromisoformat(e["date"]); t=e["lines"][0]["t"]+" "+(e["lines"][1]["t"] if len(e["lines"])>1 else "")
        if not re.search(r"\b%d\b"%d.day,t[:60]): print("START",e["date"],"|",t[:90])
    for i,l in enumerate(e["lines"]):
        if i and (R.match(l["t"][:40]) or R3.match(l["t"][:40])): print("  in",e["date"],"->",n and n["date"],l["s"],i,"M" if l["m"] else "","|",l["t"][:90])
