"""Add name variants and new rows to the appendix of the project document (the only place terms are kept).
usage: python add_terms.py terms.json
terms.json: {"variants": {"<first spelling of an existing row>": ["new spelling", ...]},
             "persons"|"ships"|"places"|"goods"|"offices": [[["spelling", ...], "zh", "jp", "note"], ...]}"""
import json, sys
from common import DOC
BEFORE = {"persons": "### 8. 荷蘭人名、船名", "ships": "### 9. 待補詞條", "places": "### 4. 大宗商品與貿易物資", "goods": "### 5. 貨幣與度量衡", "offices": "### 2. 荷屬東印度公司"}
J = json.loads(open(sys.argv[1], encoding="utf-8").read())
raw = DOC.read_bytes().decode("utf-8")
nl = "\r\n" if "\r\n" in raw else "\n"
t = raw.replace("\r\n", "\n")
app = t.index("## 附錄")
nv = nr = 0
for first, more in J.get("variants", {}).items():
    k = t.find("\n| `%s`" % first, app)
    if k < 0:
        raise SystemExit("no row starts with " + first)
    e = t.index("\n", k + 1)
    cells = t[k + 1:e].split(" | ")
    for m in more:
        if "`%s`" % m.lower() not in cells[0].lower():
            cells[0] += " / `%s`" % m
            nv += 1
    t = t[:k + 1] + " | ".join(cells) + t[e:]
for kind, head in BEFORE.items():
    rows = [r for r in J.get(kind, []) if "\n| `%s`" % r[0][0] not in t[app:]]
    if rows:
        k = t.index(head, app)
        t = t[:k].rstrip("\n") + "\n" + "\n".join("| " + " / ".join("`%s`" % x for x in a) + " | %s | %s | %s |" % (z, j, n) for a, z, j, n in rows) + "\n\n" + t[k:]
        nr += len(rows)
DOC.write_bytes(t.replace("\n", nl).encode("utf-8"))
print("variants added", nv, "rows added", nr)
