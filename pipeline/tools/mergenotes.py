"""Retranslation of 2026-12-08 cut some margin notes into one 〔〕 per manuscript line. Where the version before had at most one note,
join the trailing notes back into one (zh 頁邊批註, jp 欄外注記).  usage: mergenotes.py [write]   (Claude 2026-12-08)"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
R = "C:/NTH/dejima-dagregisters-pipeline/db/"
a = sqlite3.connect(R + "pipeline_before_retry_20261208.sqlite"); b = sqlite3.connect(R + "pipeline.sqlite")
A = {e: (z, j) for e, z, j in a.execute("select entry_id,zh_hant_translation,jp_translation from entries")}
def merge(t, tag):
    m = re.search(r"(?:\n〔%s：[^〕]*〕)+\s*$" % tag, t)
    if not m: return t
    parts = re.findall(r"〔%s：([^〕]*)〕" % tag, m[0])
    if len(parts) < 2: return t
    s = ""
    for p in parts:
        p = p.strip()
        s += ("" if not s or re.search(r"[。；，、：）」]$", s) else " ") + p
    return t[:m.start()] + "\n〔%s：%s〕" % (tag, s)
n = 0
for e, v, z, j in b.execute("select entry_id,inv_nr,zh_hant_translation,jp_translation from entries").fetchall():
    if e not in A or A[e] == (z, j): continue
    if len(re.findall("〔頁邊批註", A[e][0] or "")) > 1: continue
    z2, j2 = merge(z or "", "頁邊批註"), merge(j or "", "欄外注記")
    if (z2, j2) != (z, j):
        n += 1; print(v, e, z2[z2.rfind("〔頁邊批註"):][:90].replace("\n", " "))
        if "write" in sys.argv: b.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (z2, j2, e))
b.commit(); print(n, "entries")
