"""one word for wankan(g), the small junk: zh 艚船, jp ワンカン船.  usage: wankan.py 116"""
import re, sys
sys.path.insert(0, "C:/NTH/dejima-dagregisters-pipeline/src"); sys.stdout.reconfigure(encoding="utf-8")
from common import db
c = db(); n = 0
for e, r, z, j in c.execute("select entry_id,raw_htr||coalesce(corrected_dutch,''),zh_hant_translation,jp_translation from entries where inv_nr=?", (sys.argv[1],)).fetchall():
    if not z or not ("ワンカン" in z + j or re.search("舡|艋舺|洋舡", z + j) or re.search(r"(?i)w[ae][nx]?[ck]+[ck]?[ao]", r)): continue
    a = re.sub("(?:舡船|沙船|萬[全冠康][唐帆]?船|(?<!親)王船|ワンカン船?|艋舺(?:船|（[Ww]an[^）]*）)?|洋舡|(?:小[型帆]*|舢舨|中國)?[帆唐]?船(?=（[Ww]an[ck]))(?:（[Ww]an[ck][^）]*）)?", "艚船", z)
    b = re.sub("艋舺船?(?:（[Ww]an[ck][^）]*）)?|(?:小[型帆]*|中国)?(?:唐?船|ジャンク船?|王船|万全船)（[Ww]an[ck][^）]*）|(?<!親)王船|万全船", "ワンカン船", j); b = re.sub("ワンカン（艚船）", "ワンカン船", b); b = re.sub("[快速小型帆]*船（ワンカン船?）", "ワンカン船", b); b = re.sub("舡船|沙船|艚船|艋舺船|洋舡", "ワンカン船", b); b = re.sub("ワンカン(?!船)", "ワンカン船", b); b = re.sub("艚?ワンカン船(・ワンカン船)?", "ワンカン船", b)
    if "ワンカン" in b and "艚船" not in a: a = a.replace("舢舨", "艚船")
    if (a, b) != (z, j): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e)); n += 1
c.commit(); print("wankan", sys.argv[1], n)
