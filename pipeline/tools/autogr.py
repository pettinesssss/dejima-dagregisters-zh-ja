"""propose data/grNNN.txt lines for bracketed quiet days: runs of day entries whose heading was not rewritten by wday ("12 Dingsdag", not "Dingsdag 12=e d=o")
and that hold at most 4 text lines; the bracket text is often read as margin lines (193), so text and margin lines are joined.  usage: autogr.py 193 [FROM TO] > data/grNNN_auto.txt
review every line: "??" = no text found; the 4th field "-" drops the margin lines (they are the text).  Claude 2026-12-05"""
import json, re, sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1]; a, b = (sys.argv[2:4] + ["0000", "9999"])[:2] if len(sys.argv) > 3 else ("0000", "9999")
D = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/inv%s_before_join.json" % v, encoding="utf-8"))
RUN = re.compile(r"(?i)^\W*([NVBT]an?ga\w*\W*)?(D\W{0,3})?(A\W{0,3}o|Anno)\W*\d{0,4}\W*$|^\W*[NVBTA]an?ga[sz]a\w*\W*$")
HD = re.compile(r"(?i)^\W*(Ju\w+|April|Maart|Maij|Meij|Augustus|September|October|November|December|Januarij|Februarij)?\W*\d{0,2}\W{0,3}\w{0,2}\W*\s*\w{0,4}(ma[ae]n|d[iy]n\w*|w\w*n\w*s|don\w*|vr\w*|[zs]at\w*|[sz]on\w*)(dag|d\w{0,3})\W*")
def short(e):
    T = [l for l in e["lines"] if not l["m"]]
    return e.get("type") == "day" and e["date"] and a <= e["date"] <= b and T and not re.search(r"=e d=o$", T[0]["t"]) and len(T) <= 4
runs = []; cur = []
for e in D:
    if short(e) and (not cur or (dt.date.fromisoformat(e["date"][:10]) - dt.date.fromisoformat(cur[-1]["date"][:10])).days <= 2): cur.append(e); continue
    if len(cur) > 1: runs.append(cur)
    cur = [e] if short(e) else []
if len(cur) > 1: runs.append(cur)
for r in runs:
    parts = []
    for e in r:
        T = [l["t"].strip() for l in e["lines"] if not l["m"]]; T[0] = HD.sub("", T[0], count=1); M = [l["t"].strip() for l in e["lines"] if l["m"]]
        parts += [t for t in T + M if t and not RUN.match(t)]
    t = re.sub(r"\s*„\s*", "", " ".join(parts)); t = re.sub(r"\s+", " ", t).strip()
    print("%s | %s | %s | -" % (r[0]["date"][:10], r[-1]["date"][:10], t or "??"))
