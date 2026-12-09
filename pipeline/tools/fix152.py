"""Place and person fixes that come back in every volume (Nefa = Ningbo, Focke fori = Fukabori ...).  usage: fix152.py 152 [write]"""
import sqlite3, re, sys
v = sys.argv[1]; w = "write" in sys.argv
c = sqlite3.connect("db/pipeline.sqlite"); n = 0
K = r"[一-鿿]{2,6}"; T = r"[゠-ヿ]+"
P = [(r"N[e|i][sfv]f?a|ne[sfv]a|Nepha", "寧波", "寧波"), (r"kakb", "加古川", "加古川"), (r"[JjgG]et(?:eka|ska|sca)", "飯塚", "飯塚"), (r"Ca[jn][ae]n[o0]ss[ea]|Cajenoss[ea]|Cajanoss[ea]", "木屋瀨", "木屋瀬"), (r"[sSIJig]nasse", "稻佐", "稲佐"), (r"A[hk]oerathani", "大藏谷", "大蔵谷"), (r"moera|moero", "室津", "室津"), (r"for fock is|foeko fovi|focke forkis|focke fori", "深堀", "深堀")]
L = {"neva": "", }
def fix(t, jp):
    for pat, z, j in P:
        name = j if jp else z
        # the model's sound-for-sound rendering directly before the bracket; keep particles: cut at the last 往/往/到/從/在/艘/近/抵達 etc.
        pre = (r"[゠-ヿ]+" if jp else r"(?:那霸|卡亞諾薩|卡耶諾瑟|傑茨卡|傑特卡|斯納瑟|伊納瑟|涅薩|內薩|內瓦|尼薩|內法|涅法|卡克布|阿庫拉塔尼|阿霍拉塔尼|穆拉|福基斯|福科福維|福克福爾基斯|福克福里)")
        t = re.sub(rf"(?:{pre}|那霸|那覇|深堀|寧波|木屋瀨|木屋瀬|飯塚|稻佐|稲佐|加古川|大藏谷|大蔵谷|室津)?（(?P<s>{pat})）", lambda m: f"{name}（{m['s']}）", t)
    for a, b in [("Tosabro）", "Tosabbro）"), ("Tosabro ", "Tosabbro "), ("目付 Juhise", "目付 Jukise"), ("Timpats", "Simpats"), ("Zadaijsiro", "Sadaisiro"), ("Zadeisiro", "Sadaisiro"), ("Sadaisivo", "Sadaisiro"), ("Sukje", "Sukfe"), ("Kiseman（Kisemon）", "中山喜左衛門"), ("Kisemon（Kiseman）", "中山喜左衛門"), ("Kiseman（Kiseman）", "中山喜左衛門"), ("目付 Kisemon ", "目付中山喜左衛門"), ("目付 Kisemon", "目付中山喜左衛門"), ("目付 Kiseman", "目付中山喜左衛門"), ("Zuizemon", "Zuijemon"), ("Soejemon", "Zuijemon"), ("soujemon", "Zuijemon"), ("Soujamon", "Zuijemon"), ("Sjoejemon", "Zuijemon"), ("Zinsabro", "Insabro"), ("Sonsabro", "Insabro"), ("シンパチ（Simpatje）", "名村（Simpats）"), ("Simpatje", "名村（Simpats）"), ("ジンサブロ（Insabro）", "インサブロ（Insabro）"), ("ソンサブロ（Insabro）", "インサブロ（Insabro）"), ("ソウエモン（Zuijemon）", "ズイエモン（Zuijemon）"), ("布勞威爾（brouwer）", "布勞韋爾（brouwer）"), ("Jukse", "Sukfe"), ("Jukfe", "Sukfe"), ("貝克曼拉特", "貝克曼")]: t = t.replace(a, b)
    t = re.sub(r"ゴス[トテ]（Goste?）", "五兵衛", t); t = re.sub(r" ?\bGoste?（Goste?） ?", "五兵衛", t); t = re.sub(r" ?\bGoste?\b ?", "五兵衛", t).replace("五兵衛（五兵衛）", "五兵衛")
    t = re.sub(r"(通詞|目付|請) (?=[一-鿿])", r"\1", t)
    return t
for e, d, z, j in c.execute("select entry_id,normalized_date,zh_hant_translation,jp_translation from entries where inv_nr=?", (v,)).fetchall():
    a, b = fix(z or "", 0), fix(j or "", 1)
    for o, q in ((z or "", a), (j or "", b)):
        if o != q:
            for x, y in zip(o.split("\n"), q.split("\n")):
                if x != y:
                    i = next((k for k in range(min(len(x), len(y))) if x[k] != y[k]), 0); print(d, x[max(0, i-8):i+22], "=>", y[max(0, i-8):i+16])
    if (a, b) != (z or "", j or "") and w: c.execute("update entries set zh_hant_translation=?, jp_translation=? where entry_id=?", (a, b, e)); n += 1
c.commit(); print("written", n)
for d, j in c.execute("select normalized_date,jp_translation||zh_hant_translation from entries where inv_nr=?", (v,)):
    for m in re.finditer("ゴスト|Goste?|那覇|那霸|Tosabro\b|ユクセ|Jukse", j or ""): print("left", d, j[max(0, m.start()-12):m.end()+12].replace("\n", " "))
