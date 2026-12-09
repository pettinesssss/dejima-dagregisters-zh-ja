"""After vol_c: places in the translations that were wrong in earlier volumes (wrong persons), kana that still shows Latin names, and Chinese simplified slips.  usage: zhscan.py 149"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); v = sys.argv[1]
Z = r"助左衛門|Kiosemon|今村源右衛門|源右衛門|長三郎|庄太夫|勝左衛門|勝右衛門|Gosemon|甚三郎|末永|Sieski|國姓爺|Kisemon|Kisehmon|Simbe|島原|肥前|五兵衛|新五兵衛|七郎右衛門|大森|那霸|金門|渡邊軍藏|新吉|小判 d+ 兩"
for e, d, z in c.execute("select entry_id, normalized_date, zh_hant_translation from entries where inv_nr=? order by seq", (v,)):
    for m in re.finditer(Z, z or ""): print(e[7:], d, m[0], "|", z[max(0, m.start() - 22):m.end() + 16].replace("\n", " "))
