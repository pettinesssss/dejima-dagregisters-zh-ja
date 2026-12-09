"""Interpreter Gennemon from 1738 on = the younger Imamura Gen'emon (son of the one who died in September 1736), not Nishi Zen'emon.
Proof in the diary: 1734-09-27 Imamura's second son Kienso becomes apprentice; 1743-04-17 Gennemon's brother is Kinso; 1743-10-16 names Gennemon and Zennemon apart.
usage: gennemon.py 153"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); v = sys.argv[1]; assert int(v) >= 148; n = 0
for e, d, z, j in c.execute("select entry_id, normalized_date, zh_hant_translation, jp_translation from entries where inv_nr=?", (v,)).fetchall():
    q = [(z or ""), (j or "")]
    q = [t.replace("ゲンネモン（Gennemon）", "今村源右衛門").replace("ゲンネモン", "今村源右衛門").replace("Gennemon", "今村源右衛門") for t in q]
    q = [re.sub(r"(?<![村屋崎])源右衛門", "今村源右衛門", t) if "長崎屋" not in t else t for t in q]
    if q != [z or "", j or ""]: c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (*q, e)); n += 1
    if "西善右衛門" in q[0]: print("check: Zennemon?", d, q[0][max(0, q[0].find("西善右衛門")-20):][:36].replace(chr(10), " "))
c.commit(); print(v, "gennemon", n)
