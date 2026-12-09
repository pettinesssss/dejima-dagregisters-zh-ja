"""Run a tool that writes entries on a scratch copy of the DB and print what it would change (zh/jp, before -> after).
usage: dry.py COPY.sqlite tools/ships.py 110 111 ...   (Claude 2026-12-08)"""
import difflib, runpy, sqlite3, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
import common
cp, tool, args = sys.argv[1], sys.argv[2], sys.argv[3:]
def db():
    c = sqlite3.connect(cp, timeout=60); c.row_factory = sqlite3.Row; return c
common.db = db
before = {r[0]: (r[1], r[2], r[3], r[4]) for r in sqlite3.connect(cp).execute("select entry_id,inv_nr,normalized_date,zh_hant_translation,jp_translation from entries")}
sys.argv = [tool] + args
runpy.run_path(tool, run_name="__main__")
after = sqlite3.connect(cp).execute("select entry_id,zh_hant_translation,jp_translation from entries").fetchall()
def show(a, b):
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal": out.append("%s[%s→%s]" % (a[max(0, i1 - 6):i1], a[i1:i2], b[j1:j2]))
    return " ".join(out)
n = 0
for e, z, j in after:
    v, d, z0, j0 = before[e]
    if (z, j) != (z0, j0):
        n += 1; print("#", v, d, e); print("  zh", show(z0 or "", z or "")); print("  jp", show(j0 or "", j or ""))
print("changed", n)
