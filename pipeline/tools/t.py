"""Complete terms_NNN.json and put it into the glossary. usage: t.py 091 <<'X'
known spelling = new spelling; new spelling            (variants of a row that exists)
+ spelling; spelling | 中文 | 日文 | 說明                (new person)        ++ the same for a place or ship"""
import json, os, re, subprocess, sys
sys.stdin.reconfigure(encoding="utf-8"); P = "C:/NTH/dejima-dagregisters-pipeline/data/04_reference/terms_%s.json" % sys.argv[1]
J = json.load(open(P, encoding="utf-8")) if os.path.exists(P) else {"variants": {}, "persons": [], "places": []}
W = lambda t: [x.strip() for x in t.split(";") if x.strip()]
for l in sys.stdin.read().strip().split("\n"):
    if l.startswith("+"):
        a, z, j, n = [x.strip() for x in l.lstrip("+").split("|")]; J["places" if l.startswith("++") else "persons"].append([W(a), z, j, n])
    elif "=" in l:
        a, b = re.split(r"\s=\s", l, maxsplit=1); J["variants"][a.strip()] = J["variants"].get(a.strip(), []) + W(b)
json.dump(J, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "C:/NTH/dejima-dagregisters-pipeline/tools/terms_for.py", P], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1")); print((r.stdout + r.stderr)[-1500:])
