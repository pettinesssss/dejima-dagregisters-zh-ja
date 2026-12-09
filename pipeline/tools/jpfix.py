"""Traditional Chinese characters in the Japanese column -> Japanese ones. usage: jpfix.py 091"""
import sys; sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src")
from common import db
M = [("頁邊批註", "欄外注記"), ("買辦", "買弁"), ("辦", "弁")] + list(zip("彥內戶狀禱德溫淺鹽對發體國變應會圖實寫屬廣擔氣澤灣當畫盜禮稅縣總聲舊莊萬藥裝觀證讀貳賣轉邊鐵關隨顯黃齊壽攝樂為眾個單嚴團壓參兩號龍龜瀧濱淨權檢櫻歸歲殘殺每沒渴痲絲經繪續縱繩聯臺與藝處虛蠟蟲衛覺觸譯譽豐賴跡踐輕遞遲郵鄉醫釀鑄錢錄閱險雜靈靜額顏餘驅驛驗鬥鷄點黨齒麥", "彦内戸状祷徳温浅塩対発体国変応会図実写属広担気沢湾当画盗礼税県総声旧荘万薬装観証読弐売転辺鉄関随顕黄斉寿摂楽為衆個単厳団圧参両号竜亀滝浜浄権検桜帰歳残殺毎没渇麻糸経絵続縦縄聯台与芸処虚蝋虫衛覚触訳誉豊頼跡践軽逓遅郵郷医醸鋳銭録閲険雑霊静額顔余駆駅験闘鶏点党歯麦"))
c, n = db(), 0
for e in c.execute("select entry_id i, jp_translation t from entries where inv_nr=?", (sys.argv[1],)).fetchall():
    t = e["t"] or ""; u = t
    for a, b in M: u = u.replace(a, b)
    if u != t: c.execute("update entries set jp_translation=? where entry_id=?", (u, e["i"])); n += 1
c.commit(); print("jp characters:", n, "entries")
