"""What stands inside a gap: lines with a weekday or a short number start in those entries. usage: gapsee.py 094 1681-03-10 1681-04-23"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8"); E = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1], encoding="utf-8"))
for d in sys.argv[2:]:
    k = next(i for i, e in enumerate(E) if e["date"] == d); e = E[k]; print("==", d, "scans %d-%d" % (e["scan_start"], e["scan_end"]), len(e["lines"]), "lines; next", E[k + 1]["date"], "scan", E[k + 1]["scan_start"])
    for i, l in enumerate(e["lines"]):
        if not l["m"] and (i < 2 or re.search(r"(?i)\b[a-z]{2,8}da[cg]|^\W*\d{1,2}\W|^.{0,25}\b(d\W?o|dito)\b", l["t"][:40]) or len(l["t"]) < 12): print("  ", i, l["s"], l["t"][:80])
