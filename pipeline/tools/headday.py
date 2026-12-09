"""Translations that open with another day number than the date of their entry (the machine misread the number, the split by weekday is right): put the right number.
usage: headday.py 138 [write] [all]      without "all" only those whose weekday in the heading is the weekday of the date are changed      entries that begin with several days ("星期二 9 日、星期三 10 日") are only shown"""
import datetime, re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db(); v = sys.argv[1]; n = 0
for e in c.execute("select entry_id i, normalized_date d, zh_hant_translation z, jp_translation j from entries where inv_nr=? and type='day'", (v,)).fetchall():
    day = int(e["d"][8:]) if e["d"] else 0
    a = re.match(r"((?:星期.|同月|\d+ 月|[，、。\s])*?)(\d{1,2})( 日)", e["z"] or ""); b = re.match(r"((?:[日月火水木金土]曜日|同月|\d+月|[、。\s])*?)(\d{1,2})(日)", e["j"] or "")
    if not a or int(a[2]) == day: continue
    many = len(re.findall(r"\d{1,2} 日", e["z"][:60])) > 1 or abs(int(a[2]) - day) < 8 and int(a[2]) < day and re.search(r"這.{0,3}天|[至到]", e["z"][:60])
    w = re.match(r"\D{0,3}星期(.)", e["z"]); w = w and "一二三四五六日".find(w[1]) == datetime.date.fromisoformat(e["d"]).weekday()
    if not w and "all" not in sys.argv: many = True
    print("show" if many else "fix ", e["i"], e["d"], e["z"][:44].replace("\n", " "), "|", (e["j"] or "")[:34].replace("\n", " "))
    if "write" in sys.argv and not many:
        z = a[1] + str(day) + a[3] + e["z"][a.end():]; j = b[1] + str(day) + b[3] + e["j"][b.end():] if b and int(b[2]) != day else e["j"]
        c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (z, j, e["i"])); n += 1
c.commit(); print(v, "changed", n)
