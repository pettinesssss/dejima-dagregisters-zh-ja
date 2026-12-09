"""Variants given under ANY known spelling -> terms file for add_terms.py (which wants the first spelling of the row), then runs it.
usage: terms_for.py in.json     same shape as terms.json; unknown keys are reported"""
import json, re, subprocess, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import glossary
J = json.load(open(sys.argv[1], encoding="utf-8")); M = {}
for a, z, j, n in glossary():
    L = [x.strip() for x in re.sub(r"[`※]", "", a).split("/")]
    for x in L: M.setdefault(x.lower(), (L[0], z))
V = {}
for k, more in J.get("variants", {}).items():
    if k.lower() not in M: print("UNKNOWN", k); continue
    V.setdefault(M[k.lower()][0], []).extend(m for m in more if m.lower() not in M or M[m.lower()][0] == M[k.lower()][0] or print("  already another row:", m, M[m.lower()]))
J["variants"] = V; json.dump(J, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(subprocess.run([sys.executable, "C:/NTH/dejima-dagregisters-pipeline/src/add_terms.py", sys.argv[1]], capture_output=True, text=True, encoding="utf-8"))
