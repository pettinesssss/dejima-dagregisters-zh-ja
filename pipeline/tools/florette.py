"""florette garen: one writing, 絹紡絲線 / 絹紡糸 (later.md).  Only entries whose Dutch has florette.  usage: florette.py [write]   (Claude 2026-12-08)"""
import re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8"); c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); n = 0
ZH = r"florette ?絲線|以廢絲紡成的絲線|以廢絲紡成的|粗絲線|廢絲線|花絲線|散絲線|散絲|精練絲線|絹絲紡線|絹絲紗|(?<=、)花線"
JP = r"フロレット（florette）糸|フローレット糸|フレット糸|絹紡糸（フロレット）|フロレット糸|屑繭紡績糸|屑繭糸|屑絹糸|絹屑糸|玉糸|(?<!絹)紡績糸"
for e, v, d, o, z, j in c.execute("select entry_id,inv_nr,normalized_date,coalesce(corrected_dutch,raw_htr),zh_hant_translation,jp_translation from entries").fetchall():
    k = len(re.findall(r"(?i)flor[eo]t", o or ""))
    if not k: continue
    a, b = re.sub(ZH, "絹紡絲線", z or ""), re.sub(JP, "絹紡糸", j or "")
    a = a.replace("絹紡絲線（florette garen）", "絹紡絲線（florette garen）")
    if (a, b) != (z or "", j or ""):
        n += 1; print(v, d, e, "dutch", k, "zh", a.count("絹紡絲線"), "jp", b.count("絹紡糸"))
        if "write" in sys.argv: c.execute("update entries set zh_hant_translation=?,jp_translation=? where entry_id=?", (a, b, e))
c.commit(); print(n, "entries")
