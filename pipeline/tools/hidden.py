"""Lines inside an entry that look like the start of another day, also with j/J/i/V read for a digit. usage: hidden.py 078 ; tight list, read by eye"""
import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
E=json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json"%sys.argv[1],encoding="utf-8"))
N=r"(?:primo|ult\w{0,3}|[VPvp]\W?(?:ro|r|mo|m|rmo)|[\djJiI]{1,2})"
R=re.compile(r"\W{0,3}(?:[A-Z][a-z]+\W{1,3})?"+N+r"(?:\W{0,3}(?:en|n|e|ens|end|ende|tot|den|r|o)?\W{0,3}"+N+r"?){0,8}\W{0,4}[dD]\W{0,3}(?:[o0]s?\b|\W)")
R2=re.compile(r"W{0,2}w{0,2}W{0,3}[dD]W{1,3}[o0]b")
for e,n in zip(E,E[1:]+[None]):
    for i,l in enumerate(e["lines"]):
        if i and not l["m"] and (R.match(l["t"]) or R2.match(l["t"])): print(e["date"],"->",n and n["date"],l["s"],i,"|",l["t"][:90])
