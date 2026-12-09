"""Every entry on one line, short ones (1-8 lines) with their whole text: shows which days belong together.  usage: elist.py 157"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
for e in json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8")):
    L = [("M|" if l["m"] else "") + l["t"] for l in e["lines"]]; print(e["date"], "s%d" % e["scan_start"], len(L), " ¦ ".join(L)[:230 if len(L) < 9 else 75])
