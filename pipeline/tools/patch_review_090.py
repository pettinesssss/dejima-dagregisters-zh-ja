"""Hand corrections of volume 90 (by Claude, after Sol's review). Can be run again."""
import sys; sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
P = [("1677-08-16", "zh", "將 6 至 58 錢的小判", "將 56 至 58 錢的小判"), ("1677-08-16", "jp", "小判を6乃至58匁に対して68匁", "56～58匁の小判を68匁"),
     ("1677-07-27", "zh", "1 分利", "百分之百的利潤"),
     ("1677-08-31", "jp", "進行了公司第一回商品展観日。本月抵達此地的唐船有：\n12艘 來自台灣的唐船\n[若干]艘 來自廈門及漳州諸島的唐船\n[若干]艘 來自東京（越南北部）的唐船\n1艘 來自バタヴィア的唐船\n2艘 來自シャム的唐船",
      "会社の商品の第1回展観日を行った。今月、当地に到着した唐船は次のとおり。\n台湾から12隻\n厦門および漳州諸島から［若干］隻\n東京（ベトナム北部）から［若干］隻\nバタヴィアから1隻\nシャムから2隻")]
c = db()
for d, k, a, b in P:
    col = {"zh": "zh_hant_translation", "jp": "jp_translation"}[k]; r = c.execute("select entry_id i, %s t from entries where inv_nr='090' and normalized_date=?" % col, (d,)).fetchone()
    if r["t"].count(a) == 1: c.execute("update entries set %s=? where entry_id=?" % col, (r["t"].replace(a, b), r["i"])); print("ok", d, k)
    else: print("-", d, k, r["t"].count(a), b in r["t"])
c.commit()
