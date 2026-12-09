"""After group.py: right weekday/day headings, day numbers of the margin that stuck to the first line, page heads, empty lines; then run recut.py step2.  Extra edits from data/fxNNN.txt:  date:line new text (empty = drop) ; date M text (adds a margin note).  Lists the days that are missing.  usage: fincut.py 170 1759-11-26 1760-11-11"""
import copy, datetime as dt, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8"); v, d0, d1 = sys.argv[1:4]; R = "C:/NTH/dejima-dagregisters-pipeline/"; P = R + "data/02_parsed_entries/inv%s.json" % v
D = json.load(open(P, encoding="utf-8")); W = ["Maendag", "Dingsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaturdag", "Sondag"]; E = {e["date"]: e for e in D if e["date"]}
m0 = next((l for e in D for l in e["lines"] if l["m"]), D[-1]["lines"][0]); f = R + "data/fx%s.txt" % v
if os.path.exists(f):
    for r in open(f, encoding="utf-8").read().split("\n"):
        if not r.strip() or r[0] == "#": continue
        q = re.match(r"(\d{4}-\d\d-\d\d)(?::(\d+)| (M)) ?(.*)", r); e = E[q[1]]
        if q[3]: e["lines"].append(dict(copy.deepcopy(m0), t=q[4], s=e["scan_end"]))
        else: e["lines"][int(q[2])]["t"] = q[4]
    for e in D: e["lines"] = [dict(copy.deepcopy(l), t=x) for l in e["lines"] for x in l["t"].split(" // ")]  # " // " in an edit = more lines
MO = r"(?:Jan+uar[iy]j?|[JI]ann?uarij|Februar[iy]j?|Maert|Maart|April|Meij|Maij|[JI]unij|[JI]un[iy]|[JI]ulij|Aug\w+|September|October|Novembert?|December|Decemb\w*)"
H = re.compile(r"(?:" + MO + r" )?(?:[JI]?apan |en |Sapar van )?(?:ten |en )?Compto\w*|(?:" + MO + r" )[JI]apan|(?:\d |[A-Z]'? )?(?:A\W{0,3}o?\W*)?(?:" + MO + r"\W*)?1[67]\d\d\W*(?:" + MO + r")?\W*|(?:Anno|An|Ao)\W*1\d\d\d\W*|(?:\d )?" + MO + r" A\W{0,3}o?\W*1\d\d\d\W*|(?:\w\|)?[NVBTMW]?[ae]?n?ga[sz]a\w*\W*k?\w*", re.I)
for e in D:
    if not e["date"]: continue
    d = dt.date.fromisoformat(e["date"]); L = e["lines"]
    if re.fullmatch(r"\w+d ?ag\W* \d+=e d=o", L[0]["t"].strip()):
        h = "%s %d=e d=o" % (W[d.weekday()], d.day)
        if h.split()[1] != L[0]["t"].split()[1]: print("heading", e["date"], L[0]["t"], "->", h)
        L[0]["t"] = h
        if len(L) > 1 and not L[1]["m"]: L[1]["t"] = re.sub(r"^\W{0,2}%d[157t]?(?![\d:½])\W*\s*(?:[eo]\W? )?" % d.day, "", L[1]["t"])
    q = []
    for k, l in enumerate(L):
        t = l["t"].strip()
        if not t: continue
        if k and H.fullmatch(t): print(e["date"], "|", t); continue
        q.append(l)
    e["lines"] = q
json.dump(D, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
assert len({x["entry_id"] for x in D}) == len(D); S = {e["date"] for e in D}; d = dt.date.fromisoformat(d0); mis = []
while str(d) <= d1:
    if str(d) not in S: mis.append(str(d)[5:])
    d += dt.timedelta(1)
print(len(D), "missing:", mis); print("empty:", [e["entry_id"] for e in D if not e["lines"]])
