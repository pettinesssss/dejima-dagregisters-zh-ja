"""Hand fixes for 151 after vol_c (names, Nefa = Ningbo)."""
import sqlite3, re
c = sqlite3.connect("db/pipeline.sqlite"); n = 0
Z = [("Kiosemon", "中山喜左衛門"), ("那霸（Nefa）", "寧波（Nefa）"), ("涅薩（Nesa）", "寧波（Nesa）"), ("貝克曼拉特", "貝克曼"), ("それを辦妥", "已照此辦妥"), ("Jukse", "Sukfe"), ("Jnkse", "Sukfe"), ("Sukse", "Sukfe"),
     ("奉行 Tagt warrakoki ijno Cammi 樣", "奉行萩原伯耆守樣"), ("Fatsjemon 殿（Fatsjemon）", "八左衛門殿（Fatsjemon）"), ("Batssemon 殿（Batssemon）", "八左衛門殿（Batssemon）"), ("問 Fatsjemon 殿", "問八左衛門殿"), ("但 Batssemon 殿", "但八左衛門殿"),
     ("Tosabro", "Tosabbro"), ("副目付野間（Kiobij）", "副目付野間 Kiobij")]
J = [("キオセモン", "中山喜左衛門"), ("那覇（Nefa）", "寧波（Nefa）"), ("ベークマンラート", "ベークマン"), ("ファツェモン（Fatsjemon）", "八左衛門（Fatsjemon）"), ("バツセモン（Batssemon）", "八左衛門（Batssemon）"),
     ("奉行タフト・ワラコキ・イノ・カミ（Tagt warrakoki ijno Cammi）様", "奉行萩原伯耆守様"), ("トサブロ（Tosabro）", "トサブロ（Tosabbro）"), ("ファツェモン", "八左衛門"), ("バツセモン", "八左衛門")]
for e, d, z, j in c.execute("select entry_id,normalized_date,zh_hant_translation,jp_translation from entries where inv_nr='151'").fetchall():
    a, b = z or "", j or ""
    for x, y in Z: a = a.replace(x, y)
    for x, y in J: b = b.replace(x, y)
    if (a, b) != (z or "", j or ""): c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (a, b, e)); n += 1
c.commit(); print("fixed", n)
for d, j in c.execute("select normalized_date,jp_translation from entries where inv_nr='151'"):
    for m in re.finditer("那覇|Kiosemon|Jukse|Jnkse|Sukse|ユクセ|ユクフェ", j or ""): print(d, j[max(0, m.start()-12):m.end()+12].replace("\n", " "))
