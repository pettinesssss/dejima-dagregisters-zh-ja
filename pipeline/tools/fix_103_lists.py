"""Four junk lists of volumes 101 and 103, numbers read from the scans by Claude (101: 79, 86; 103: 91-92, 115); all add up to the totals written in the manuscript."""
import sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db()


def put(e, zh, jp):
    t = list(c.execute("select zh_hant_translation, jp_translation from entries where entry_id=?", (e,)).fetchone())
    for k, R in ((0, zh), (1, jp)):
        for a, b, new in R:
            i = t[k].index(a); j = t[k].index(b, i); t[k] = t[k][:i] + new + t[k][j:]
    c.execute("update entries set zh_hant_translation=?, jp_translation=?, raw_htr=raw_htr where entry_id=?", (*t, e))


Z = lambda f, L: "".join(f % (n, p) + "\n" for p, _, n in L)
J = lambda f, L: "".join(f % (q, n) + "\n" for _, q, n in L)
A = [("福州", "福州", 7), ("寧波", "寧波", 10), ("高州（cooschie）", "高州（cooschie）", 1)]
B = [("廈門", "廈門（アモイ）", 2), ("漳州（chinchiouw）", "漳州（chinchiouw）", 5), ("泉州（chianjouw）", "泉州（chianjouw）", 1), ("南京", "南京", 8), ("普陀山（foedassan）", "普陀山（foedassan）", 4), ("廣州", "広州", 1)]
put("inv103_s0091_05",
    [("7 艘來自福州的唐船", "累計", Z("%d 艘唐船來自%s", A)), ("累計", "承前頁", "累計 18 艘，轉入下頁\n"), ("承前頁", "來自廈門", "承前頁 18 艘唐船\n"), ("來自廈門", "共計 39", Z("%d 艘同前來自%s", B))],
    [("福州からの唐船7隻", "繰越", J("%sからの唐船%d隻", A)), ("繰越", "裏面より", "計18隻、次頁へ繰越\n"), ("裏面より", "廈門", "前頁より繰越18隻\n"), ("廈門", "計39隻", J("%sからの同船%d隻", B))])
C = [("福州", "福州", 2), ("泉州", "泉州", 3), ("漳州", "漳州", 2), ("溫州（Ougsiou）", "温州（Ougsiou）", 1), ("高州", "高州", 1), ("Sangajouw", "Sangajouw", 2), ("普陀山", "普陀山", 1), ("廈門", "廈門（アモイ）", 3), ("東京（越南北部）", "トンキン", 1)]
put("inv103_s0115_01", [("2 艘同上前往福州", "共計 30", Z("%d 艘同上前往%s", C) + "7 艘艚船（wanckang）前往南京\n")],
    [("同船2隻、福州へ", "計30隻", "".join("同船%d隻、%sへ\n" % (n, q) for _, q, n in C) + "ワンカン（wanckang）船7隻、南京へ\n")])
D = [("泉州", "泉州", 5, 2), ("巴達維亞", "バタヴィア", 2, 2), ("馬六甲", "マラッカ", 1, 1), ("暹羅", "シャム", 2, 2), ("廈門", "廈門（アモイ）", 6, 1), ("南京", "南京", 5, 1), ("高州", "高州", 2, 1)]
put("inv101_s0079_03", [("來自泉州 5 艘", "抵達 44 艘", "".join("來自%s %d 艘，其中 %d 艘已卸貨\n" % (p, n, g) for p, _, n, g in D) + "來自其他各處 21 艘\n")],
    [("泉州より5隻", "44隻の唐船が", "".join("%sより%d隻、うち%d隻荷揚げ済\n" % (q, n, g) for _, q, n, g in D) + "その他諸方より21隻\n")])
put("inv101_s0086_02", [("普陀山／寧波", "福州 13", "普陀山 3 艘\n寧波 12 艘\n"), ("柬埔寨（Cambodia）", "潮州 2", "柬埔寨 1 艘\n大泥（Patani） 1 艘\n")],
    [("普陀山／寧波", "福州13", "普陀山3艘\n寧波12艘\n"), ("カンボジア（Cambodia）", "潮州2", "カンボジア1艘\nパタニ1艘\n")])
c.commit(); print("ok")
