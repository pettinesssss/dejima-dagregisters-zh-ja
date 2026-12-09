"""names.py ... auto puts close spellings into terms_NNN.json as variants of an existing glossary row. For the volumes far from the ones the
glossary was built on (1613-1624: 1840s; 53-67: 1630s-40s) a close spelling of a Japanese person is nearly always another man (Saksitsiro,
Uemura Sakushichiro 1846, became 吉雄定次郎). This takes out of terms_NNN.json every variant that points at a row of section 7 (Japanese persons)
and, if add_terms.py has already put them into the appendix, takes them out of that row again. Variants of offices, places, lords stay.
Unknown names then stay in their Dutch spelling, as the producer decided (persons to be settled at the end).  Claude 2026-12-06
usage: prune_auto.py NNN [write]"""
import json, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import DOC, ROOT
v = sys.argv[1]; P = ROOT / ("data/04_reference/terms_%s.json" % v)
J = json.load(open(P, encoding="utf-8"))
raw = DOC.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"; t = raw.replace("\r\n", "\n")
a, b = t.index("### 7. 日本人名"), t.index("### 8. 荷蘭人名")
import glob, re
mine = {r[0][0] for f in glob.glob(str(ROOT / "data/04_reference/terms_*.json")) if re.search(r"terms_(16\d\d|0[5-6]\d)\.json$", f)
        for r in json.load(open(f, encoding="utf-8")).get("persons", [])}  # rows added for these volumes themselves stay usable
OFFICE = re.compile(r"領主|藩|奉行|乙名|檢使|通詞|代官|目付|町年寄|房東|大名|老中|將軍|天皇|國|島|町|村|寺|社|屋|會所|船")
NAME = re.compile(r"(郎|衛門|兵衛|之助|助|藏|蔵|太夫|大夫|之進|丞|守|介|吉|作|八|七|平|次|治|彌|藤|門|衛|松|馬|内|內|夫|三|五|六|九|十|吾|輔)$")
APP = t.index("## 附錄")
def rowpos(first):  # the row whose spellings (first cell) hold this one; names.py may name any of them, not only the first
    q = "`%s`" % first.lower(); k = APP
    while (k := t.find("\n| `", k + 1)) >= 0:
        if q in t[k + 1:t.index(" | ", k + 1)].lower(): return k
    return -1
drop = {}
for first, more in list(J["variants"].items()):
    if first in mine: continue
    k = rowpos(first); zh = t[k + 1:t.index("\n", k + 1)].split(" | ")[1].replace("（待核）", "").strip() if k >= 0 else ""
    if a < k < b or NAME.search(zh) and not OFFICE.search(zh):
        drop[first] = more; del J["variants"][first]
for first, more in drop.items():
    k = rowpos(first); e = t.index("\n", k + 1); cells = t[k + 1:e].split(" | ")
    old = cells[0]
    for m in more: cells[0] = cells[0].replace(" / `%s`" % m, "")
    if cells[0] != old: t = t[:k + 1] + " | ".join(cells) + t[e:]
    print("drop", first, "<-", more, "(taken out of the appendix too)" if cells[0] != old else "")
print(len(drop), "person variants dropped,", len(J["variants"]), "kept:", list(J["variants"]))
if "write" in sys.argv:
    json.dump(J, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    DOC.write_bytes(t.replace("\n", nl).encode("utf-8")); print("written")
