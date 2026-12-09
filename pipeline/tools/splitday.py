"""later.md: days that sit inside the day before (translation complete, no entry of their own) -> their own entry, without translating again.
Dutch body is cut at line k (0-based); margin lines (0-based indices in M1) stay with the first day, the rest go to the new one.
Translations are cut at a marker; margin notes are given per day (index lists into the 〔〕 notes, or written out when one note covers both days).
usage: splitday.py [write]   (Claude 2026-12-08)"""
import json, re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect("C:/NTH/dejima-dagregisters-pipeline/db/pipeline.sqlite"); c.row_factory = sqlite3.Row
cols = [r[1] for r in c.execute("pragma table_info(entries)")]
ALL, NONE = "all", ()
# entry, k, new date, margin lines kept on day 1, zh marker, jp marker, prefix for zh/jp day 2, zh notes (day1, day2), jp notes (day1, day2)
S = [("inv091_s0074_01", 11, "1678-11-01", {33, 34, 35, 36}, "11 月 1 日，星期二。", "11月1日、火曜日。", ("", ""),
      (["〔頁邊批註：新奉行明日即將抵達。唐船抵達。奉行到來。〕"], ["〔頁邊批註：3 艘船漂航而去。必須立即前往向奉行辭行。獲准晉見兩位大人。表達了慣常的客套。要求運來更好的商品。〕"]),
      (["〔欄外注記：新任の奉行が明日到着予定。唐船が現れる。奉行の到着。〕"], ["〔欄外注記：船3隻が出帆する。直ちに奉行へ暇乞いに赴かねばならない。両殿への謁見に導かれる。通例の挨拶を述べる。より良き商品をもたらすよう申し渡す。〕"])),
     ("inv092_s0049_05", 8, "1679-09-01", {24}, "星期五。隨今晨", "金曜日。今朝", ("1 日，", "1日、"),
      (["〔頁邊批註：抵達之唐船。〕"], ["〔頁邊批註：新任命之日本老中。又一新任小通詞。〕"]), (["〔欄外注記：到着せし唐船。〕"], ["〔欄外注記：新任の日本老中ら。新たな小通詞。〕"])),
     ("inv096_s0034_01", 18, "1682-12-01", ALL, "星期二，12 月 1 日。", "火曜日、12月1日。", ("", ""), (ALL, NONE), (ALL, NONE)),
     ("inv094_s0027_04", 11, "1681-01-03", ALL, "3 日，星期五。", "3日、金曜日。", ("", ""), (ALL, NONE), (ALL, NONE)),
     ("inv094_s0061_02", 7, "1681-04-08", set(), "星期二，8 日。", "火曜日、8日。", ("", ""), (NONE, ALL), (NONE, ALL)),
     ("inv094_s0071_02", 12, "1681-04-20", {116, 117, 118}, "星期日，同月 20 日。", "日曜日、同月20日。", ("", ""), ([0], "rest"), ([0], "rest")),
     ("inv094_s0087_02", 3, "1681-06-10", set(), "星期二，10 日。", "1681年6月10日（火）。", ("", ""), (NONE, NONE), (NONE, NONE)),
     ("inv094_s0107_02", 7, "1681-09-02", ALL, "2 日，星期二。", "2日、火曜日。", ("", ""), (ALL, NONE), (ALL, NONE)),
     ("inv094_s0121_01", 7, "1681-09-25", {27, 28, 29}, "星期四，25 日。", "木曜日、25日。", ("", ""), ([0], "rest"), ([0], "rest")),
     ("inv094_s0128_06", 5, "1681-10-29", {14, 15}, "星期三，29 日。", "水曜日、29日。", ("", ""), ([0], "rest"), ([0], "rest"))]
def notes(t):  # body, [notes]
    i = t.find("\n〔頁邊批註") if "〔頁邊批註" in t else t.find("\n〔欄外注記")
    if i < 0: return t, []
    return t[:i], re.findall(r"〔[^〕]*〕", t[i:])
def pick(N, spec, other=None):
    if spec == ALL: return N
    if spec == "rest": return [n for i, n in enumerate(N) if i not in other]
    if spec and isinstance(spec[0], int): return [N[i] for i in spec]
    return list(spec)
def cut(t, mark, pre, spec):
    b, N = notes(t); i = b.index(mark)
    b1, b2 = b[:i].rstrip("\n "), pre + b[i:].lstrip()
    n1 = pick(N, spec[0]); n2 = pick(N, spec[1], spec[0]) if spec[1] != NONE else []
    if spec[0] == NONE: n1 = []
    if N and isinstance(spec[0], list) and spec[0] and isinstance(spec[0][0], str): assert len(N) == 1, (mark, N)
    j = lambda b, n: b + ("\n" + "\n".join(n) if n else "")
    return j(b1, n1), j(b2, n2)
for eid, k, nd, M1, zm, jm, pre, zs, js in S:
    r = dict(c.execute("select * from entries where entry_id=?", (eid,)).fetchone())
    if c.execute("select 1 from entries where inv_nr=? and normalized_date=?", (r["inv_nr"], nd)).fetchone(): print("exists", nd); continue
    L, C = r["raw_htr"].split("\n"), r["corrected_dutch"].split("\n"); assert len(L) == len(C), eid
    M = [m - 1 for m in json.loads(r["margin_lines"] or "[]")]
    if M1 == ALL: M1 = set(M)
    p1 = [i for i in range(len(L)) if (i < k and i not in M) or i in M1]; p2 = [i for i in range(len(L)) if i not in p1]
    pos = {i: (1, p1.index(i) + 1) for i in p1}; pos.update({i: (2, p2.index(i) + 1) for i in p2})
    def side(js_, part):
        out = []
        for x in json.loads(js_ or "[]"):
            ln = int(str(x.get("line", 0)).rstrip("M") or 0)
            if ln and ln - 1 in pos and pos[ln - 1][0] == part: out.append({**x, "line": pos[ln - 1][1]})
            elif not ln and part == 1: out.append(x)
        return json.dumps(out, ensure_ascii=False)
    z1, z2 = cut(r["zh_hant_translation"], zm, pre[0], zs); j1, j2 = cut(r["jp_translation"], jm, pre[1], js)
    print("==", r["inv_nr"], r["normalized_date"], "->", nd, "| dutch", len(p1), len(p2), "| d2:", C[p2[0]][:40])
    print("  zh1 ...", z1[-60:].replace("\n", "⏎")); print("  zh2", z2[:50].replace("\n", "⏎"), "...", z2[-50:].replace("\n", "⏎"))
    print("  jp2", j2[:40].replace("\n", "⏎"), "...", j2[-40:].replace("\n", "⏎"))
    if "write" not in sys.argv: continue
    c.execute("update entries set seq=seq+1 where inv_nr=? and seq>?", (r["inv_nr"], r["seq"]))
    n = {**r, "entry_id": eid + "b", "seq": r["seq"] + 1, "normalized_date": nd, "model_date": nd, "scan_start": r["scan_end"],
         "raw_htr": "\n".join(L[i] for i in p2), "corrected_dutch": "\n".join(C[i] for i in p2), "margin_lines": json.dumps([p2.index(i) + 1 for i in p2 if i in M]),
         "corrections": side(r["corrections"], 2), "illegible": side(r["illegible"], 2), "unmatched": "[]", "persons": "[]", "new_entities": "[]", "zh_hant_translation": z2, "jp_translation": j2}
    c.execute("insert into entries(%s) values(%s)" % (",".join(cols), ",".join("?" * len(cols))), [n[x] for x in cols])
    c.execute("update entries set raw_htr=?,corrected_dutch=?,margin_lines=?,corrections=?,illegible=?,zh_hant_translation=?,jp_translation=? where entry_id=?",
              ("\n".join(L[i] for i in p1), "\n".join(C[i] for i in p1), json.dumps([p1.index(i) + 1 for i in p1 if i in M]), side(r["corrections"], 1), side(r["illegible"], 1), z1, j1, eid))
c.commit()
