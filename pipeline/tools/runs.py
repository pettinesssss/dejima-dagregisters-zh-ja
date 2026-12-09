"""Runs of very short entries (bracketed quiet days): which belong together.  usage: runs.py 147"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8"); E = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8")); run = []
def out(r):
    if len(r) > 1:
        print("--")
        for e in r: print(e["date"], "s%s" % e["scan_start"], " ¦ ".join(("M|" if l["m"] else "") + l["t"] for l in e["lines"])[:210])
for e in E:
    n = sum(not l["m"] for l in e["lines"])
    if n <= 4: run.append(e)
    else:
        if run: run.append(e)
        out(run); run = []
out(run)
