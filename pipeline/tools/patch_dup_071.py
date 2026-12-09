"""Volume 71: scan 50 is a second photograph of scan 49, so the entry of 1658-09-08 repeated the days 4 to 7 September. Keeps only its own text. Can be run again."""
import json, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
from run_stage import apply_corrections
c = db()
r = dict(c.execute("select * from entries where entry_id='inv071_s0049_04'").fetchone())
L = r["raw_htr"].split("\n")
a = max(i for i, l in enumerate(L) if l.startswith("8: d„o smorgens"))
if a:
    b = len(L) - 1 if L[-1].startswith("komen 6") else len(L)
    raw = "\n".join(L[a:b])
    sh = lambda k: json.dumps([{**x, "line": int(x["line"]) - a} for x in json.loads(r[k] or "[]") if a < int(x["line"]) <= b], ensure_ascii=False)
    co = sh("corrections")
    cut = lambda t, s, m: "\n".join(x for x in t[t.rindex(s):].split("\n") if not x.startswith(m))
    c.execute("update entries set raw_htr=?,corrections=?,illegible=?,unmatched=?,corrected_dutch=?,margin_lines='[]',scan_start=50,zh_hant_translation=?,jp_translation=? where entry_id=?",
              (raw, co, sh("illegible"), sh("unmatched"), apply_corrections(raw, json.loads(co))[0],
               cut(r["zh_hant_translation"], "同月 8 日，", "〔頁邊"), cut(r["jp_translation"], "同月8日、", "〔欄外"), r["entry_id"]))
    c.commit()
r = c.execute("select * from entries where entry_id='inv071_s0049_04'").fetchone()
print(r["corrected_dutch"], r["zh_hant_translation"], r["jp_translation"], sep="\n--\n")
