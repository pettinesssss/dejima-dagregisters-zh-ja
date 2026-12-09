"""Numbers of three junk lists of volume 101, read from the scans by Claude (scans 26 and 71); the transcription had lost them."""
import sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db()
def put(e, zh, jp):
    z, j = c.execute("select zh_hant_translation, jp_translation from entries where entry_id=?", (e,)).fetchone()
    for a, b in zh: assert z.count(a) == 1, (z.count(a), a); z = z.replace(a, b)
    for a, b in jp: assert j.count(a) == 1, (j.count(a), a); j = j.replace(a, b)
    c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (z, j, e))
P = [("廈門", "廈門（アモイ）", 16, 12), ("泉州", "泉州", 1, 1), ("福州", "福州", 16, 14), ("寧波（nepha）", "寧波（nepha）", 6, 4), ("潮州（chiemeesjoe）", "潮州（chiemeesjoe）", 1, 1), ("Dijmuij", "Dijmuij", 4, 4), ("寧波（noeijeba）", "寧波（noeijeba）", 1, 1)]
Q = [("爪哇（ava）", "ジャワ（ava）", 1, 1), ("廣州", "広州", 9, 8), ("Sangootsie", "Sangootsie", 1, 1), ("寧波（nimpo）", "寧波（nimpo）", 1, 1), ("巴達維亞", "バタヴィア", 1, 1), ("普陀山", "普陀山", 1, 1), ("暹羅", "シャム", 1, 1)]
z, j = c.execute("select zh_hant_translation, jp_translation from entries where entry_id='inv101_s0071_10'").fetchone()
A = lambda t, a, b: t[t.index(a):t.index(b)]
Z = lambda L: "".join("%d 艘唐船來自%s，其中 %d 艘已卸貨\n" % (n, p, g) for p, _, n, g in L)
J = lambda L: "".join("%sからの唐船%d隻、うち荷揚げ済%d隻\n" % (p, n, g) for _, p, n, g in L)
put("inv101_s0071_10", [(A(z, "16 艘唐船來自廈門", "前述唐船計 45"), Z(P)), (A(z, "1 艘唐船來自阿瓦", "9 艘來自各地"), Z(Q)), ("又有共計 [原件字跡不清] 艘", "又有 [艘數原件空白] 艘")],
    [(A(j, "廈門（アモイ）からの唐船16", "前述の唐船計45"), J(P)), (A(j, "アヴァ（Ava）", "諸地方から9隻"), J(Q)), ("計[判読不能]隻", "［隻数は原本空白］隻")])
put("inv101_s0026_04", [("[4 艘前往] 南京", "5 艘前往南京"), ("[?] 艘前往廈門", "1 艘前往廈門"), ("[?] 艘前往福州", "3 艘前往福州"), ("牠們運來", "它們運來"), ("但牠們", "但它們")], [("南京へ[4隻]", "南京へ5隻"), ("廈門へ[?]隻", "廈門（アモイ）へ1隻"), ("福州へ[?]隻", "福州へ3隻")])
put("inv101_s0069_04", [("\n1 艘來自寧波", "\n3 艘來自寧波")], [("寧波から1隻", "寧波から3隻")])
c.commit()
