import json,re
from common import db
c=db(); cols=[r[1] for r in c.execute("pragma table_info(entries)")]
get=lambda v,d: dict(c.execute("select * from entries where inv_nr=? and normalized_date=?",(v,d)).fetchone())
def rep(v,d,pz,pj):
    r=get(v,d); z,j=r["zh_hant_translation"],r["jp_translation"]
    for a,b in pz: assert a in z,(d,a); z=z.replace(a,b)
    for a,b in pj: assert a in j,(d,a); j=j.replace(a,b)
    c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,r["entry_id"]))
rep("074","1661-08-09",[("峇里小袋 1 袋","清酒 1 桶")],[("バリの小袋1袋","清酒1樽")])
r=get("075","1662-04-01")
c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",("4 月 1 日。"+r["zh_hant_translation"],"4月1日。"+r["jp_translation"],r["entry_id"]))
rep("075","1662-04-15",[("同日，自戶塚","同月 15 日，自戶塚")],[("同日、戸塚","同月15日、戸塚")])
rep("075","1662-07-02",[("同日。一艘","同月 2 日。一艘")],[("同日。諸島","同月2日。諸島")])
rep("075","1662-08-25",[("同日，星期五","同月 25 日，星期五")],[("同日、金曜日","同月25日、金曜日")])
r=get("077","1664-01-02")
c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",("同月 2 日。"+r["zh_hant_translation"],"同月2日。"+r["jp_translation"],r["entry_id"]))
def split(v,d,line,nd,zc,jc,fixz=(),fixj=(),cut=None):
    r=get(v,d); L=r["raw_htr"].split("\n"); C=r["corrected_dutch"].split("\n"); assert len(L)==len(C)
    k=next(i for i,l in enumerate(L) if l.startswith(line)); co=json.loads(r["corrections"] or "[]"); il=json.loads(r["illegible"] or "[]")
    z,j=r["zh_hant_translation"],r["jp_translation"]; zi,ji=z.index(zc),j.index(jc)
    z1,z2,j1,j2=z[:zi].strip(),z[zi:].strip(),j[:ji].strip(),j[ji:].strip()
    for a,b in fixz:
        assert a in z1+z2; z1,z2=z1.replace(a,b),z2.replace(a,b)
    for a,b in fixj:
        assert a in j1+j2; j1,j2=j1.replace(a,b),j2.replace(a,b)
    if v=="075":  # the illegible note belongs to the first half
        n1=re.search(r"\n〔讀不通的片段：.*",z2,re.S); z1+=n1[0]; z2=z2[:n1.start()]
        n2=re.search(r"\n〔判読不能箇所の原文：.*",j2,re.S); j1+=n2[0]; j2=j2[:n2.start()]
    e=cut or len(L)
    ln=lambda x:int(str(x.get("line",0)).rstrip("M") or 0)
    c.execute("update entries set seq=seq+1 where inv_nr=? and seq>?",(v,r["seq"]))
    n={**r,"entry_id":r["entry_id"]+"b","seq":r["seq"]+1,"normalized_date":nd,"model_date":nd,"raw_htr":"\n".join(L[k:e]),"corrected_dutch":"\n".join(C[k:e]),"scan_start":r["scan_end"],
       "corrections":json.dumps([{**x,"line":ln(x)-k} for x in co if ln(x)>k],ensure_ascii=False),"illegible":json.dumps([{**x,"line":ln(x)-k} for x in il if ln(x)>k],ensure_ascii=False),"unmatched":"[]","persons":"[]","new_entities":"[]",
       "zh_hant_translation":z2,"jp_translation":j2}
    c.execute("insert into entries(%s) values(%s)"%(",".join(cols),",".join("?"*len(cols))),[n[x] for x in cols])
    c.execute("update entries set raw_htr=?,corrected_dutch=?,corrections=?,illegible=?,zh_hant_translation=?,jp_translation=? where entry_id=?",("\n".join(L[:k]),"\n".join(C[:k]),json.dumps([x for x in co if ln(x)<=k],ensure_ascii=False),json.dumps([x for x in il if ln(x)<=k],ensure_ascii=False),z1,j1,r["entry_id"]))
    print(nd,z2[:40],"|",j2[:40],"|",z1[-40:])
split("075","1662-04-26","2=en d:o","1662-04-27","同月 2 日，長崎奉行","同月2日、奉行",[("同月 2 日，長崎奉行","同月 27 日，長崎奉行"),("別無他法。——","別無他法。")],[("同月2日、奉行","同月27日、奉行"),("なかったからである。——","なかったからである。")])
split("077","1664-04-27","28=en 29=en","1664-04-28","同月 28 日、29 日","同月28日、29日",[("1664 年 5 月。","")],[("1664年5月。","")])
# the same man in older volumes
for e in c.execute("select entry_id,zh_hant_translation z,jp_translation j from entries where zh_hant_translation is not null").fetchall():
    z=e["z"].replace("德·羅伊","德羅伊").replace("甲斐庄 Dimpats","甲斐庄傳八郎"); z=re.sub(r"Gimpatsco 樣","傳八郎樣（Gimpatsco）",z)
    j=e["j"].replace("甲斐庄ディンパツ","甲斐庄伝八郎").replace("ギンパツコ（Gimpatsco）様","伝八郎様（Gimpatsco）").replace("ディンパト（Dimpat）様","伝八郎様（Dimpat）")
    z=z.replace("Carpentier、de Roij 及","Carpentier、德羅伊及")
    if (z,j)!=(e["z"],e["j"]): c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?",(z,j,e["entry_id"])); print("name",e["entry_id"])
r=get("073","1660-09-07"); print([m for m in re.findall(r".{12}(?:長子|Dimpat).{14}",r["zh_hant_translation"])])
c.commit()
