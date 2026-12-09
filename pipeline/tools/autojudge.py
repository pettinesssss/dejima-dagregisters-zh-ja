"""Which of Sol's findings not to take, by the standing rules in 交接說明.md ("判 Sol 審校意見的習慣"), for volumes judged in bulk
(198-249, 2026-12-07: their third pass had been left undone). Prints "NNN no-list" for vol_c.sh.
Not taken: a name finding whose current text holds a glossary name (appendix zh) that the fix drops; Nepha/Nesa/Nefa -> 那霸,
Cammon -> 金門, 廣南 -> 東京; findings argued from totals or sums; p:s turned into 擔 is fine (that is the rule's direction).
usage: autojudge.py 198 199 ...   Claude 2026-12-07"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import DOC
t = DOC.read_text(encoding="utf-8"); app = t[t.index("## 附錄"):]
names = set()
for row in re.findall(r"\n\| `[^\n]*", app):
    c = row.split(" | ")
    if len(c) > 2:
        for z in re.split(r"[（）()、，;；/]", c[1]):
            z = z.strip()
            if len(z) >= 2 and re.search(r"[\u4e00-\u9fff]", z): names.add(z)
SUM = re.compile(r"合計|總數|總計|加總|倒推|相加|乘以|算出|按各列|小計|匯率應為|算錯")
for v in sys.argv[1:]:
    F = json.load(open("C:/NTH/dejima-dagregisters-pipeline/data/05_sol/review%s.json" % v, encoding="utf-8"))
    no = []
    for i, f in enumerate(F):
        if not any(f.get("found", [])): continue
        k = "zh" if f["found"][0] else "jp"; cur, fix, why, nl = f.get(k) or "", f.get(k + "_fix") or "", f.get("why") or "", f.get("nl") or ""
        if f["type"] == "name" and any(n in cur and n not in fix for n in names): no.append(i); continue
        if re.search(r"(?i)\bne[psf]h?a\b", nl) and "那霸" in fix or re.search(r"(?i)cammon", nl) and "金門" in fix or "廣南" in cur and "東京" in fix: no.append(i); continue
        if f["type"] == "number" and SUM.search(why): no.append(i); continue
    print(v, ",".join(map(str, no)) or "-")
