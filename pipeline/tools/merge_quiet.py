"""Quiet days joined by a brace beside "niet besonders voorgevallen" become one entry dated by the first day (as in 79, 84-86). Run after ingest.py, before load_db.py; can be run again.
usage: merge_quiet.py 087 [dry]      "dry" only prints"""
import json, re, sys, datetime as dt
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
sys.stdout.reconfigure(encoding="utf-8")
from layout import WD
P = "C:/NTH/dejima-dagregisters-pipeline/data/02_parsed_entries/inv%s.json" % sys.argv[1]
E = json.load(open(P, encoding="utf-8"))
DAYS = ["maendagh", "dijnsdagh", "woensdagh", "donderdagh", "vrijdagh", "saterdagh", "sondagh"]
NIETS = re.compile(r"[^a-z]*(?:nie[tl]s?|geen|negt|nict)\b(?!.*\b(?:als|dan|maer|maar|soo)\b).{0,55}", re.I)
D = lambda e: dt.date.fromisoformat(e["date"])


def empty(e):
    """None = not a quiet day; "" = only the date; text = the note "nothing happened" """
    if e["type"] != "day" or any(l["m"] for l in e["lines"]):
        return None
    t = " ".join(l["t"] for l in e["lines"])
    t = re.sub(r"^\W*(?:(?:\d{1,2}(?:en?)?|[a-z]{1,2}|p\W?r?\W?mo)\b)?(?:\W{0,3}en?\b)?(?:\W*\b(?:[dp]\W{0,3}o|do|dito)\b)?[\W_]*(?:%s|\w{1,7}d\W?agh?|\w{2,6}da\w{1,3})?[\W_]*(?:(?:\d{1,2}|[a-z]{1,2})\b)?(?:\W*\b(?:d\W{0,3}o|do|dito)\b)?[\W_]*" % WD, "", t, count=1, flags=re.I)
    if not re.sub(r"[\W_\d]|\b(?:d?o|en|do|e|de)\b", "", t):
        return ""
    return t if NIETS.fullmatch(t) else None


out, run = [], []


def flush():
    if len(run) > 1 and any(not empty(e) for e in run):
        a, rest = run[0], max((empty(e) for e in run), key=len)
        l0 = a["lines"][0]
        days = [D(a) + dt.timedelta(k) for k in range((D(run[-1]) - D(a)).days + 1)]
        a["lines"] = [{**l0, "t": ", ".join("%d: %s" % (d.day, DAYS[d.weekday()]) for d in days)}, {**l0, "t": re.sub(r"^\W+|[\W\d]+$", "", rest) + "." if rest else "niet besonders voorgevallen."}]
        a["scan_end"] = run[-1]["scan_end"]
        print("brace", a["date"], run[-1]["date"], len(run), "|", rest or "(no note read)")
        out.append(a)
    else:
        for e in run:
            print("  single", e["date"], " / ".join(l["t"] for l in e["lines"])[:90])
        out.extend(run)
    run.clear()


for e in E:
    if empty(e) is None or run and (D(e) - D(run[-1])).days != 1:
        flush()
    (out if empty(e) is None else run).append(e)
flush()
print(len(E), "->", len(out))
if "dry" not in sys.argv:
    json.dump(out, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
