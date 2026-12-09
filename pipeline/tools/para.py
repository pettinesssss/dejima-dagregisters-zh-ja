"""likely starts of paragraphs of a long entry (the line before is short or ends with a full stop). usage: para.py 119 1708-05-02 [from-to]"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8"); v, d = sys.argv[1:3]; a, b = map(int, sys.argv[3].split("-")) if len(sys.argv) > 3 else (0, 9999)
for e in json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % v, encoding="utf-8")):
    if e["date"] != d: continue
    L = [(i, l) for i, l in enumerate(e["lines"]) if not l["m"]]
    for (i, p), (k, l) in zip(L, L[1:]):
        if a <= k <= b and (re.search(r"[.\-—]\W*$", p["t"]) and not re.search(r"\w[.]$", p["t"][-3:]) or len(p["t"]) < 26 or re.match(r"\W{0,3}(\d{1,2}|p=?r?m|ult)\W", l["t"], re.I)): print(k, l["s"], l["t"][:56], "   <", p["t"][-16:])
