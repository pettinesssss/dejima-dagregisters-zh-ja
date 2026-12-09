"""Change the reading of a glossary row and note the change for the volumes done (config/name_fixes.json; all volumes are replaced at the end).
usage: rowfix.py <<'X'     first spelling | new zh | new jp | new note"""
import glob, json, sqlite3, sys
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8"); R = "C:/NTH/dejima-dagregisters-pipeline/"
P = glob.glob("C:/NTH/荷*正體中文版*.md")[0]; S = open(P, encoding="utf-8", newline="").read(); J = R + "config/name_fixes.json"; F = json.load(open(J, encoding="utf-8"))
D = sqlite3.connect("file:" + R + "db/pipeline.sqlite?mode=ro", uri=True); E = D.execute("select substr(entry_id,4,3), zh_hant_translation from entries where zh_hant_translation is not null").fetchall()
for l in sys.stdin.read().strip().split("\n"):
    a, z, j, n = [x.strip() for x in l.split("|")]; m = [x for x in S.split("\n") if x.startswith("| `%s`" % a)]
    if len(m) != 1: print("row?", a, len(m)); continue
    c = m[0].rstrip("\r").split(" | "); V = sorted({v for v, t in E if c[1] in t}); S = S.replace(m[0], " | ".join([c[0], z, j, n]) + " |" + ("\r" if m[0].endswith("\r") else ""))
    if V and c[1] != z: F.append({"from_zh": c[1], "to_zh": z, "from_jp": c[2], "to_jp": j, "vols": ",".join(V), "why": n})
    print(a, c[1], "->", z, V)
open(P, "w", encoding="utf-8", newline="").write(S); json.dump(F, open(J, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
