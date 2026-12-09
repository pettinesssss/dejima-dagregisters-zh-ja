"""Casseros(sen) on Deshima are the owners of the houses (房東／家主), not the innkeepers (旅宿主人／宿主) of Osaka, Miaco and Jedo. usage: casero.py entry_id ..."""
import sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); from common import db
c = db()
for e in sys.argv[1:]:
    z, j = c.execute("select zh_hant_translation, jp_translation from entries where entry_id=?", (e,)).fetchone()
    Z = z.replace("旅宿主人即倉庫與住宅的房東", "房東即倉庫與住宅的屋主").replace("旅宿主人", "房東")
    J = j.replace("旅宿主人", "宿主").replace("宿主", "家主").replace("家主たち、すなわち家主たち", "家主たち")
    if (Z, J) != (z, j): c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (Z, J, e)); print(e, "changed")
c.commit()
