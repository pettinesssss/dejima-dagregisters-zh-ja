"""Chinese column written in Japanese (kana in it), or Japanese column without kana: the model mixed up the languages. usage: kana.py [082 ...]"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
sys.stdout.reconfigure(encoding="utf-8")
for r in db().execute("select * from entries where zh_hant_translation is not null order by inv_nr,seq"):
    if sys.argv[1:] and r["inv_nr"] not in sys.argv[1:]:
        continue
    z, j = r["zh_hant_translation"], r["jp_translation"] or ""
    k = re.findall(r"[ぁ-んァ-ヶ]+", z)
    if sum(map(len, k)) > 2 or len(j) > 25 and len(re.findall(r"[ぁ-ん]", j)) < 0.08 * len(j):
        print(r["inv_nr"], r["normalized_date"] or r["entry_id"], r["status"], "zh kana:", k[:8], "| jp:", j[:40].replace("\n", " "))
