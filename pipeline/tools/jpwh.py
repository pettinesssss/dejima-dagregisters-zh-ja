"""Japanese side of the warehouses De Doorn / De Lelij: the name itself is always 茨 / 百合 (no katakana, no 荊棘, no katakana gloss).
The words around it (倉庫, 蔵, quotes) are left as the translation wrote them. Only in entries whose Dutch names that warehouse.
usage: jpwh.py [write]   (Claude 2026-12-08)"""
import difflib, re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite")
K = [("茨", r"(?:デ・?|ト・?)?(?:ドールン|ドーレン|ドゥールン)", r"(?:刺棘|荊棘|いばら|刺槐|荊|棘)(?!の道)", r"(?i)door[en]"),
     ("百合", r"(?:デ・?)?(?:レリイ|レリー|レーリー|レリ|リリー)(?![セ])", r"(?:ユリ)", r"(?i)le+l")]
n = 0
for e, v, d, o, j in c.execute("select entry_id,inv_nr,normalized_date,coalesce(corrected_dutch,'')||coalesce(raw_htr,''),jp_translation from entries where jp_translation is not null").fetchall():
    b = j
    for to, kata, kan, lat in K:
        if not re.search(lat, o): continue
        k2 = "(?:%s|%s)" % (to, kan)
        b = re.sub("%s（「?%s」?）" % (k2, kata), to, b)      # 茨（デ・ドールン）, 荊棘（ドールン） -> 茨
        b = re.sub("%s（「?%s」?）" % (kata, k2), to, b)      # ドールン（荊棘） -> 茨
        b = re.sub("(%s)((?:土蔵|蔵|倉庫|倉)」?)（「?%s(?:土蔵|蔵|倉庫|倉)?」?）" % (k2, kata), lambda m: to + m[2], b)  # 荊棘蔵（ドールン） -> 茨蔵
        b = re.sub(kata, to, b)
        b = re.sub("(「?%s」?)（%s）" % (to, k2), r"\1", b)  # 「百合」（百合） -> 「百合」
        b = re.sub(kan + "(?=」?(?:（[^）]{0,14}）)?」?(?:倉|蔵|土蔵|の倉庫|の蔵|両|と|および|及び|、|・|において|に|から|へ|の屋根|の扉))", to, b)
    if b != j:
        n += 1; s = []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, j, b, autojunk=False).get_opcodes():
            if op != "equal": s.append("%s[%s→%s]%s" % (j[max(0, i1 - 5):i1], j[i1:i2], b[j1:j2], j[i2:i2 + 5]))
        print(v, d, " ".join(s).replace("\n", " "))
        if "write" in sys.argv: c.execute("update entries set jp_translation=? where entry_id=?", (b, e))
c.commit(); print(n, "entries")
