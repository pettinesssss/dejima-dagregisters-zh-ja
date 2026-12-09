"""Days of which only the heading stands there ("Dingsdag 9", "Woensdag 10", then "Donderdag 11 niets voorgevallen"): the headings go to the next entry. usage: headonly.py 128"""
import json, re, sys
p = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1]; E = json.load(open(p, encoding="utf-8")); out, pend, n = [], [], 0
for e in E:
    if e["type"] == "day" and len(e["lines"]) == 1 and re.fullmatch(r"\w+dag \d+=e d=o", e["lines"][0]["t"]): pend += e["lines"]; n += 1; s0 = e["scan_start"]; continue
    if pend: e["lines"] = pend + e["lines"]; e["scan_start"] = min(e["scan_start"], pend[0]["s"]); pend = []
    out.append(e)
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("merged", n, "entries left", len(out))
