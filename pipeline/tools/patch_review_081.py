"""Hand corrections found in the spot review of volumes 78-81, also for the same words in older volumes (2026-12-02)."""
import sys
sys.path.insert(0,"C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
c=db()
def rep(v,d,pz=(),pj=()):
    R=[dict(r) for r in c.execute("select * from entries where inv_nr=? and normalized_date=?",(v,d))]
    for col,P in (("zh_hant_translation",pz),("jp_translation",pj)):
        for a,b in P:
            H=[r for r in R if a in (r[col] or "")]
            if not H:
                print("  already done / not found",v,d,a) if any(b in (r[col] or "") for r in R) else sys.exit("%s %s: %s"%(v,d,a)); continue
            for r in H: r[col]=r[col].replace(a,b); c.execute("update entries set %s=? where entry_id=?"%col,(r[col],r["entry_id"]))
# wijntint (also read as wijnsint) is red wine: not distilled, not white, not ink
rep("069","1655-12-08",[("蒸餾酒與葡萄酒","紅葡萄酒與葡萄酒")],[("蒸留酒と葡萄酒","赤ワインと葡萄酒")])
rep("069","1655-12-15",[("蒸餾酒","紅葡萄酒")],[("蒸留酒","赤ワイン")])
rep("072","1659-09-09",[("洋墨水","紅葡萄酒"),("濃稠烏黑的墨水","濃稠色深的"),("足夠的墨水原料","足夠的墨料")],[("ワインインク","赤ワイン"),("十分なインク原料","十分な墨の材料")])
rep("074","1661-04-04",[("白葡萄酒","紅葡萄酒")],[("白ワイン","赤ワイン")])
rep("078","1665-04-15",[("少許葡萄酒","少許紅葡萄酒")],[("白ワイン（葡萄酒）と肴","赤ワインと肴")])
# burgemeesteren der straten: the heads of the wards, not the town elders
rep("078","1665-07-20",[("長崎各町町年寄","長崎各町乙名")],[("町の町年寄たち","町の乙名たち")])
rep("079","1666-09-07",[("乃是去月 7 月 15 日","乃是今年 7 月 15 日")])
rep("081","1667-11-19",[("被這家或那家小偷小摸的日本人、甚或未經我們許可或未做登記便被帶出","被某些手腳不乾淨的日本人、甚或由他們自己，未經我們許可、也不登記便帶出")])
rep("081","1668-09-24",[("在此期間，我們關於","因這一耽擱，我們關於")])
# Sumia is not the house of Sumitomo (that is the Izumiya named next to it)
rep("081","1668-05-08",[("銅供應商住友與泉屋","銅供應商 Sumia 與泉屋"),("我們目前在長崎坐處，簡直就像聾子、啞巴和囚犯一樣","我們目前在日本，簡直就像啞巴、聾子和囚犯一樣"),("鍍銀的茶壺和盆","鍍銀的藥罐（yakan，煮水壺）和盆")],[("銅商人である住友と泉屋","銅商人であるスミア（Sumia）と泉屋")])
# the island of the priests: Putuoshan, plundered by the Dutch fleet in 1665 ("possoesan" in volume 79, 1666-06-28)
rep("081","1668-05-23",[("居住在南台（原文作神父島）的中國僧侶","居住在僧侶島（原文 papen Eijlant，應是普陀山）的中國僧侶"),("並在荷蘭人已購買並付款的生絲中查獲並扣押了這筆款項","並從荷蘭人已購買並付款的生絲裡找出、扣下抵數"),("密陀僧","鉛丹")],[("南台（原文はパーペンベルフ）に居住する","僧侶の島（原文 papen Eijlant、普陀山か）に居住する"),("密陀僧（あるいは鉛丹）","鉛丹")])
rep("079","1666-06-28",[("一座名為 possoesan 的島嶼","一座名為 possoesan 的島嶼（應是普陀山）")],[("possoesanという島","possoesan（普陀山か）という島")])
# spiauter is zinc
import re
for r in c.execute("select entry_id,inv_nr v,normalized_date d,corrected_dutch t,zh_hant_translation z,jp_translation j from entries where zh_hant_translation is not null").fetchall():
    if re.search(r"(?i)\bsp[ie]+[au]+[uw]?ter",re.sub(r"\s+"," ",r["t"])) or (r["v"],r["d"]) in (("071","1658-03-23"),("072","1659-01-02")):
        z,j=r["z"].replace("白鑞","亞鉛"),re.sub("白鑞|白目","亜鉛",r["j"])
        if (z,j)!=(r["z"],r["j"]): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,r["entry_id"])); print("zinc",r["v"],r["d"])
c.commit()
# the page head of volume 80 ("on the highway", "in the factory Nagasaki") is no text; days written over two lines are one date
for r in c.execute("select entry_id,zh_hant_translation z,jp_translation j from entries where inv_nr='080'").fetchall():
    z,j=r["z"],r["j"]
    z=re.sub(r"〔頁邊批註：在官道上〕\n?","",z).replace("3 月 9 日星期三。\n在大陸路上：\n","")
    j=re.sub(r"〔欄外注記：[^〕]{0,4}(?:大街道|街道)[^〕]{0,6}〕\n?","",j).replace("3月9日水曜日、\n大街道にて：\n","")
    z=re.sub(r"^(.{0,40}及)\n",r"\1",z); j=re.sub(r"^(.{0,40}および)\n",r"\1",j)
    z=re.sub(r"\n於長崎商館。$","",z); j=re.sub(r"\n長崎商館にて。$","",j)
    z=z.replace("巴達維亞的巴達維亞總督","巴達維亞總督"); j=j.replace("バタヴィアのバタヴィア総督","バタヴィア総督")
    if (z,j)!=(r["z"],r["j"]): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,r["entry_id"])); print("head",r["entry_id"])
for r in c.execute("select entry_id,zh_hant_translation z,jp_translation j from entries where zh_hant_translation like '%屡%' or jp_translation like '%原件字跡不清%'").fetchall():
    c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(r["z"].replace("屡","屢"),r["j"].replace("原件字跡不清","判読不能"),r["entry_id"])); print("mark",r["entry_id"])
rep("079","1666-07-09",[("同日。今日天氣","同月 9 日。今日天氣")],[("同日。本日は好天","同月9日。本日は好天")])
rep("078","1665-07-17",[("同日，天氣宜人","同月 17 日，天氣宜人")],[("同日、好天","同月17日、好天")])
c.commit()
# the day Hamel and seven others came from Korea
rep("079","1666-09-14",[("於 1653 年 8 月 16 日經歷一場長達 5 天的可怕風暴，快帆船斯佩維爾號在濟州島失事時曾參與搶救；此 8 人姓名如下","是快帆船斯佩維爾號的船員；該船經一場長達 5 天的可怕風暴，於 1653 年 8 月 16 日在濟州島失事。此 8 人姓名如下"),("於午後 1 小時被送至","於下午 1 時被送至"),("熱蘭遮城號","澤蘭迪亞號（Zeelandia）"),("鐵砲手","砲手"),("德賴普（de Dijp）","德賴普（de Rijp）")],
    [("ス佩ヴィル号","スペルウェル号"),("ゼーランディア城号","ゼーランディア号"),("鉄砲撃ち","砲手")])
# Chinese-only characters in the Japanese text
for r in c.execute("select entry_id,jp_translation j from entries where jp_translation is not null").fetchall():
    j=r["j"]
    for a,b in (("讉船","櫓船"),("戶","戸"),("狀","状"),("谞","艪"),("査阅","査閲"),("戥子（秤）","秤"),("戥子","秤"),("舢板","サンパン"),("舢舨","サンパン"),("買辦","買弁"),("啞","唖")): j=j.replace(a,b)
    if j!=r["j"]: c.execute("update entries set jp_translation=? where entry_id=?",(j,r["entry_id"])); print("jp",r["entry_id"])
c.commit()
rep("080","1667-08-08",[("〔1667 年 8 月，於長崎商館〕","")],[("赫レ赫ティフヘイト","ヘレフティフヘイト"),("〔1667年8月、長崎商館にて〕","")])
rep("080","1667-02-14",[("〔1667 年 2 月於長崎商館，第 18 頁〕","")],[("〔1667年2月、長崎商館にて、第18葉〕","")])
# 's keijsers factoor = Sacquemon, the shogun's purveyor; 代官 is Pheso (rentmeester)
W="(?:將軍的)?(?:代理商（factoir）|商務代理|代理町年寄|代理人|經紀商|代官)"
for r in c.execute("select entry_id,inv_nr,normalized_date d,zh_hant_translation z,jp_translation j from entries where inv_nr in ('077','078','080','081') and zh_hant_translation like '%作右衛門%'").fetchall():
    z=re.sub("(?<!前)(將軍的)?(?:代理商（factoir）|商務代理|代理町年寄|代理人|經紀商|代官|(?<!御用)商人)(?=作右衛門)",lambda m:(m[1] or "")+"御用商人",r["z"])
    z=z.replace("將軍代官作右衛門","將軍御用商人作右衛門")
    j=re.sub("(将軍の)?(?:代官|調達人|代行者である|代行者|町年寄代行|代理人|御用達の|代買人（factoir）であり|(?<!御用)(?<!用達)商人)(?=作右衛門)",lambda m:(m[1] or "")+"御用商人",r["j"])
    if (z,j)!=(r["z"],r["j"]): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,r["entry_id"])); print("factoor",r["inv_nr"],r["d"])
rep("081","1667-11-15",[("代官兼經紀人平藏殿與作右衛門殿","代官平藏殿與御用商人作右衛門殿")],[("代官にして売買仲介人たる平蔵殿および作右衛門殿","代官平蔵殿および御用商人作右衛門殿")])
rep("081","1667-12-07",[("代官、代辦及","代官、御用商人及")],[("代官、代弁人、","代官、御用商人、")])
rep("081","1667-12-25",[("代官及長崎代官禮物","將軍的代官和長崎的御用商人禮物")],[("代官および長崎代官への","将軍の代官および長崎の御用商人への")])
rep("081","1667-12-26",[("升任代官時","升任將軍的御用商人時")],[("から代官に昇進","から将軍の御用商人に昇進")])
rep("081","1668-10-08",[("係官（factoir）","御用商人（factoir）")],[("係官（factoir）","御用商人（factoir）")])
rep("081","1668-04-06",[("代理商（factoir）","御用商人")] if 0 else [],[("代買人（factoir）","御用商人")])
c.commit()
# caruw = taruw, wheat; the copper price is in taels (the sign before 16. 5. was read as guilders)
rep("081","1668-09-23",[("Caruw 商人來到","小麥商人來到"),("因米價昂貴，Caruw 價格亦極高","因米價昂貴，小麥價格亦極高")],[("カルー（Caruw）商人ら","小麦商人ら"),("カルーも同様に","小麦も同様に")])
rep("081","1668-09-15",[("16 盾 5 斯圖伊弗","每擔 16 兩 5 錢")],[("16盾5ストイフェル","1ピクル16テール5匁")])
rep("081","1667-12-17",[("向長崎奉行支付的款項，用以開銷","須向本市繳納的款項，用以支付"),("分得 1134，小通詞分得 440，","分得 1134 兩，小通詞分得 440 兩，")],[("各自1134、小通詞は440を","各自1134テール、小通詞は440テールを")])
c.commit()
rep("069","1656-10-31",[("2000 包 Caruw","2000 包小麥")],[("Caruw 2000俵","小麦2000俵")])
c.commit()
# the sign for teijlen is often read as the guilder sign: prices per picul, per last, wages per man (10 maes = 1 teijl adds up, 20 stuivers does not)
def tael(v,d):
    for r in c.execute("select entry_id,zh_hant_translation z,jp_translation j from entries where inv_nr=? and normalized_date=?",(v,d)).fetchall():
        z=re.sub(r"(\d[\d.]*) ?盾(?: ?(\d+) ?(?:斯圖伊弗|錢))?(?: ?(\d+) ?便尼)?",lambda m:m[1]+" 兩"+(" %s 錢"%m[2] if m[2] else "")+(" %s 分"%m[3] if m[3] else ""),r["z"])
        j=re.sub(r"(\d[\d.]*)ギルダー(?:(\d+)(?:ストイフェル|匁))?(?:(\d+)ペニング)?",lambda m:m[1]+"テール"+(m[2]+"匁" if m[2] else "")+(m[3]+"分" if m[3] else ""),r["j"])
        if (z,j)==(r["z"],r["j"]): continue
        c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,r["entry_id"]))
        print("tael",v,d,re.findall(r"\d[\d.]* 兩(?: \d+ 錢)?(?: \d+ 分)?",z),re.findall(r"\d[\d.]*テール(?:\d+匁)?(?:\d+分)?",j))
for k in "068:1655-10-05 070:1656-11-15 070:1657-02-01 071:1658-07-13 072:1659-10-11 073:1660-09-20 073:1660-09-24 074:1661-08-12 074:1661-09-01 077:1664-08-03 077:1664-08-13 077:1664-08-16 077:1664-10-16 079:1666-01-05 080:1667-08-21 081:1667-11-16 081:1667-11-17 081:1668-09-07 081:1668-10-20".split(): tael(*k.split(":"))
c.commit()
