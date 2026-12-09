"""Table of the volumes from 90 on (dates, words, entries, checks, cost by tokens, Sol's corrections) -> written between the two marks in the project document, section 7. usage: stats.py"""
import glob, json, re, sys
from pathlib import Path
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import DOC, db, usd
c = db(); R = Path("C:/NTH/dejima-dagregisters-pipeline"); rows, T = [], [0] * 6
for v, n, p, a, b in c.execute("select inv_nr, count(*), sum(status='qa_passed'), min(normalized_date), max(normalized_date) from entries group by inv_nr order by inv_nr").fetchall():
    cost = sum(usd(m, i, k, o, True) for m, i, k, o in c.execute("select model, input_tokens, cached_tokens, output_tokens from runs where entry_ids like ? or pack_id like ?", ("%inv" + v + "_%", "%inv" + v + "_%")))
    T[5] += cost
    if v.isdigit() and 68 <= int(v) < 90: continue
    w = sum(len((r[0] or "").split()) for r in c.execute("select raw_htr from entries where inv_nr=?", (v,)))
    f = R / "config/review" / (v + ".json"); s = len(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else 0
    rows.append("| %s | %s 至 %s | %s | %d | %d | %d | %s | %.2f |" % (v.lstrip("0"), a, b, format(round(w, -1), ","), n, p, n - p, s or "沒審", cost))
    for i, x in enumerate((w, n, p, s, cost)): T[i] += x
t = ("| 卷 | 起止 | 詞數（約） | 條目 | 自動檢查通過 | 要人看 | Sol 查出並改掉 | 花費（按 token 算，美元） |\n| :-- | :-- | --: | --: | --: | --: | --: | --: |\n" + "\n".join(rows) +
     "\n| 合計 | | %s | %d | %d | %d | %d | %.2f |\n\n全部已做的卷（第 68 卷起）按 token 算共約 %.2f 美元，合約 %d 港元。" % (format(round(T[0], -3), ","), T[1], T[2], T[1] - T[2], T[3], T[4], T[5], T[5] * 7.8))
d = DOC.read_text(encoding="utf-8"); m = re.search(r"(<!-- 量產表開始 -->\n).*?(\n<!-- 量產表結束 -->)", d, re.S)
if m: DOC.write_text(d[:m.end(1)] + t + d[m.start(2):], encoding="utf-8")
print(t)
for n, q, e in (("Gemini", "gemini%", "no new requests since 2026-12-03"), ("OpenAI", "gpt%", "credit 87 USD, may be used up")):
    a = sum(usd(r[0], *r[1:]) for r in c.execute("select model, input_tokens, cached_tokens, output_tokens, batch_id from runs where model like ?", (q,)))
    print("%s, ALL requests (%s): %.2f USD = %d HKD" % (n, e, a, a * 7.8))
