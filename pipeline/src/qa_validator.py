"""Automatic checks of stage 2 (project document, section 5). usage: python qa_validator.py 068 [--retry [--batch]] [--workers 6]
Flags go to entries.qa_flags; status becomes qa_passed or needs_review. --retry translates flagged entries again, one
per request, and keeps the new version only when it has fewer flags (the old one stays in `runs`)."""
import argparse, collections, json, re
from concurrent.futures import ThreadPoolExecutor
from layout import runhead
from common import ROOT, LOCK, MODEL, usd, batch_body, batch_done, db, gemini, glossary, parse, run_batch, tidy

WD = "一二三四五六日"
JWD = "月火水木金土日"
MONEY = re.compile(r"\d[\d½¼¾/.,:]*\s*(?:r[„.:\s]*[aso]\b|ra\b|realen|t[aeh]+[ij]+l\w*|maes|mas\b|cond\w*|gl\b|gulden)", re.I)
ALLOW = set("".join(l.split("\t")[0] for l in (ROOT / "config/variant_allowlist.tsv").read_text(encoding="utf-8").splitlines()[1:]))

_s2t = None


def simplified(zh):
    global _s2t
    if _s2t is None:
        from opencc import OpenCC
        _s2t = OpenCC("s2t")
    bad = collections.Counter()
    for ch in zh:
        if "一" <= ch <= "鿿" and ch not in ALLOW and _s2t.convert(ch) != ch:
            try:
                ch.encode("cp950")  # in Big5 = a normal Traditional character
            except UnicodeEncodeError:
                bad[ch] += 1
    return "".join(bad)


def ints(s):
    """integer parts of all numbers; thousands separators removed"""
    s = re.sub(r"(?<=\d)[,，](?=\d{3}\b)", "", s)
    return collections.Counter(int(x) for x in re.findall(r"\d+", s))


def out_numbers(t):
    """numbers in a translation: also 40 000 written with a space and 16 萬 / 16万"""
    n = ints(t) | ints(re.sub(r"(?<!\d)(\d{1,3}) (?=\d{3}(?!\d))", r"\1", t))
    for m in re.finditer(r"(\d+(?:\.\d+)?) ?[萬万] ?(?:(\d{1,4})(?!\d))?", t):
        n[int(float(m[1]) * 10000 + int(m[2] or 0))] += 1
    for m in re.finditer(r"(\d+) ?千", t):
        n[int(m[1]) * 1000] += 1
    return n


def src_numbers(e):
    t = "\n".join(x for x in e["corrected_dutch"].split("\n") if not runhead(x) and not re.fullmatch(r"(?i)\W*a\W{0,3}o\W{0,3}[1-9]\d{2,3}\W*(?:[a-z]{3,9}\W*)?", x))
    t = re.sub(r"(?m)^\W*\d{1,3}\W*$", "", t)  # page numbers / stray digits on their own line
    t = re.sub(r"\n\d{1,2}\W{1,4}(?:\w )?[Dd]\W{0,2}[os]\b[^\n]{0,12}(?:\n[^\n]{0,4})?(?:\n[^\n]{0,25})?\s*$", "", t)  # catchword announcing the next day at the foot of a page
    t = re.sub(r"1/2|1/4|3/4|9/0", "", t)
    t = re.sub(r"(?<!\d)(?:[789]|10|X)\W{0,2}b\W{0,2}(?:e|er|re|r)?(?![a-z])", " ", t)  # 7b:r = september
    t = re.sub(r"(?i)(?:\ba\W{0,2}o|\bjaren?|\banno|\bden jare)\W{0,3}\d{2}\b(?!\W{0,2}\d)", " ", t)  # A:o 76
    t = re.sub(r"\b(\d{2}0)\W{0,3}([aâáà])\W{1,3}([2-9]0)\b", lambda m: "%s a %d" % (m[1], int(m[1]) // 100 * 100 + int(m[3])) if int(m[1]) % 100 < int(m[3]) else m[0], t)  # 170 a 80
    t = re.sub(r"(?i)\b(\d{1,3})([:.]?\s*[aâáà]\s*)(\d{1,3})[:.]?\W{0,3}(?=du[iyj]+[sz]\W{0,4}en)", r"\g<1>000\g<2>\g<3>000 ", t)
    t = re.sub(r"(?i)\b(\d{1,3})[:.]?\s*(?=du[iyj]+\W{0,4}[sz]\W{0,4}en)", r"\g<1>000 ", t)
    t = re.sub(r"(?i)\b(\d{1,2})[:.]?\s*(?=hondert)", r"\g<1>00 ", t)
    t = re.sub(r"^(.{0,14}?\b\d) (\d[.: ])", r"\1\2", t)  # "sondach 2 4. d:o"
    t = re.sub(r"\b(\d{1,2})[.]? ?(?:[aâáà]|off?|ofte) ?(\d{1,2})00\b", lambda m: "%d a %s00" % (int(m[1]) * 100, m[2]) if int(m[1]) < int(m[2]) else m[0], t)  # 5 a 600
    t = re.sub(r"\b(\d+) ?@", r"\g<1>000", t)  # 245 @ guldens = thousands
    t = re.sub(r"\b(\d{1,3})[:.] ?[O0](?:\.?\s+(?=[a-zA-Z])|\.?(?=t[ae]+[ij]|teij|goud|ghou|[ck]ou?b|stx|hart))", r"\g<1>000 ", t)  # 100: O taijlen = 100000, not 23: October
    t = re.sub(r"\b(\d{1,3})[:.]? (a|off|en) (\d{1,3})[:.]?\W*duijsen", r"\g<1>000 \2 \g<3>000 duijsen", t)
    t = re.sub(r"\b(\d{1,3})[:.]? ?(a|off) ?(\d{1,2})000\b", r"\g<1>000 \2 \g<3>000", t)  # 7: a 8000
    t = re.sub(r"\b5[:.]?[oa]?[:.]? (?=\d+[. ]*[-—\d])", "", t)  # gulden sign read as 5
    t = re.sub(r"\b([23])[jJ](?= ?=)", r"\g<1>1", t)  # 2j=en = 21
    t = re.sub(r"\b(\d{1,3}):000\b|\b(\d{1,3})[.:]? ?(?:[mM] (?=st)|O ?(?=t[ae]+[ij]))", lambda m: (m[1] or m[2]) + "000 ", t)  # 300:000, 10. M stucx, 30 O teijlen
    t = re.sub(r"\b(\d{1,3})[.:]?[\s—-]*(?=duij?[sz]en[dt])", r"\g<1>000 ", t)
    t = re.sub(r"\b(\d)oo\b", r"\g<1>00", t)
    n = ints(t) - collections.Counter({0: 99})
    if e["normalized_date"]:  # running heads and dates written twice
        y, _, d = map(int, e["normalized_date"].split("-"))
        n[d] = min(n[d], 1)
        n.pop(y, None)
        n += collections.Counter()
    return n


def covered(miss, t, src):
    """drop numbers that are fine: small ones written as a character (兩位), split digits (1 316 = 1316), stray digits in front of a number"""
    have = out_numbers(t)
    for k in list(miss):
        if any(v == k and c in t for c, v in CN.items()):
            del miss[k]
            continue
        if k < 1000 and k * 1000 in have and re.search(r"(?<!\d)%d[^\w\n]{0,4}[O0o@CGQp]{1,2}(?![a-nq-z])" % k, src):  # the "thousand" sign read as a letter
            del miss[k]
            continue
        for m in re.finditer(r"(?<!\d)%d(?!\d)" % k, src):
            right = re.match(r"[. ]{1,2}(\d+)", src[m.end():])
            left = re.search(r"(\d+)[. ]{1,2}$", src[:m.start()])
            if (right and (int(str(k) + right[1]) in have or (k < 400 and int(right[1]) in have))) or (left and int(left[1] + str(k)) in have) \
                    or (k < 30 and re.match(r"[^\w]*(\n|$)", src[m.end():]) and re.search(r"[A-Za-z:„][ .]*$", src[:m.start()])):
                del miss[k]
                break
    return miss


def note_name(a):
    """person names (appendix section 7) may carry glued endings: sickingos, quiemond:r"""
    from common import DOC
    global NAME_ONLY
    if NAME_ONLY is None:
        d = DOC.read_text(encoding="utf-8")
        NAME_ONLY = d[d.index("### 7. 日本人名"):d.index("### 9. 待補詞條")]
    return "| %s |" % a in NAME_ONLY


NAME_ONLY = None
CN = {"一": 1, "二": 2, "兩": 2, "両": 2, "雙": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


SHORT = r"(?=(?:donn?e?|s[ao]m\w*|[ds]{1,2})?(?![a-z]))"  # short names must end there: Beso, not besoeck


def build_terms():
    out = []
    for a, z, j, note in glossary():
        vs = [v.strip("` ") for v in a.split("/") if "※" not in v and "..." not in v]
        alt = lambda x: [y for y in [re.sub(r"[（(].*", "", x).strip(), re.sub(r"[（(].*", "", x).strip().rstrip("號号") if len(x) > 4 else ""] + re.findall(r"「(.+?)」", x) if y]
        zs, js = alt(z) + re.findall(r"「(.+?)」", note), alt(j) + re.findall(r"（([^「」（）]+)）", j) + re.findall(r"「(.+?)」", note)
        vs = [v for v in vs if len(v) > 2]
        if note_name(a):  # the source often has the given name or title only: 忠左衛門 for 牛込忠左衛門, 大和守 for 久世大和守
            zs, js = ([y for x in q for y in ([x, x[2:]] if re.fullmatch("[一-鿿]{5,}", x) else [x])] for q in (zs, js))
        if vs and zs:
            end = "" if note_name(a) else r"(?:s|e|en|n)?(?![a-z])"
            out.append((re.compile(r"(?<![a-z])(?:%s)" % "|".join(re.escape(v).replace(r"\ ", r"\s+") + (SHORT if note_name(a) and len(v) <= 5 else "") for v in sorted(vs, key=len, reverse=True)) + end, re.I),
                        vs[0], zs, js, note_name(a)))
    return out


# other wordings that are right too (key = first spelling of the glossary row), and words that only look like the term
SAME = {"Landheer": ["領主", "藩主", "大名"], "Opperbongoijs": ["檢使", "検使"], "Pancado": ["絲割符", "糸割符"], "Cambang": ["看板"], "Casoris": ["宿主", "旅宿"]}
LOOKS = re.compile(r"(?i)\bino[ -]*[ck]am+on|opper-? ?h?oo?f\w*|\bgot+[oa] s\w+mon|\b'?t opper\b|\b[ck]ang[ao]+e?[ns]*\b")

TERMS = build_terms()


def check(e, zh, jp):
    """-> list of flag dicts for one entry's translation"""
    F = []
    add = lambda k, d: F.append({"flag": k, "detail": d})
    words = len(e["raw_htr"].split())
    if not zh or not jp:
        return [{"flag": "qa_empty", "detail": ""}]
    bad = simplified(zh)
    if bad:
        add("qa_simplified", bad)
    sn = src_numbers(e)
    for name, t in (("zh", zh), ("jp", jp)):
        miss = covered(sn - out_numbers(t), t, e["corrected_dutch"])
        if miss:
            add("qa_failed_number", "%s 少了 %s" % (name, " ".join("%d" % k + ("×%d" % v if v > 1 else "") for k, v in miss.items())))
    plain = LOOKS.sub(" ", e["corrected_dutch"])
    for rx, key, zs, js, name in TERMS:
        zs, js = zs + SAME.get(key, []), js + SAME.get(key, [])
        if rx.search(e["corrected_dutch"] if name else plain):
            if not any(z in zh for z in zs):
                add("qa_name" if name else "qa_term", "zh %s → %s" % (key, zs[0]))
            if js and not any(j in jp for j in js):
                add("qa_name" if name else "qa_term", "jp %s → %s" % (key, js[0]))
    if e["type"] == "day" and e["normalized_date"] and e["date_confidence"] == "high":
        import datetime as dt
        d = dt.date.fromisoformat(e["normalized_date"])
        head = zh[:60] if re.match(r"\W*\d+( 日)?[、及 ]", zh) else zh[:24]
        last = [n for n in (d + dt.timedelta(k) for k in range(1, 9)) if re.search(r"(?<!\d)%d(?!\d)" % n.day, head)]  # several days in one entry: "14, 15, 16 and Thursday 17"
        if "星期" in head and not any("星期" + WD[n.weekday()] in head.replace("星期天", "星期日") for n in [d] + last) or not re.search(r"(?<!\d)%d(?!\d)" % d.day, head) \
                and not ((d + dt.timedelta(1)).day == 1 and re.search("最後一[日天]|末日", head)):
            add("qa_head_date", "條目是 %s 星期%s，譯文開頭：%s" % (d, WD[d.weekday()], head))
    if words > 40:
        r = len(zh) / words
        if r < 1.15:
            add("qa_short", "中文 %d 字 / 原文 %d 詞" % (len(zh), words))
    if e["type"] == "list":
        a, b = len([l for l in e["corrected_dutch"].split("\n") if re.search("[A-Za-z]{3}", l)]), len([l for l in zh.split("\n") if l.strip()])
        if b < 0.9 * a:
            add("qa_short", "貨單原文 %d 行，中文 %d 行" % (a, b))
    if re.search(r"[⟦⟧]|從略|以下省略|（略）", zh) or re.search(r"[⟦⟧]|以下略|（略）", jp):
        add("qa_mark", "譯文裡有標記或「從略」")
    return F


def severity(F):
    w = {"qa_empty": 50, "qa_head_date": 20, "qa_short": 10, "qa_mark": 10, "qa_simplified": 3, "qa_failed_number": 3, "qa_name": 3, "qa_term": 1}
    return sum(w[f["flag"]] for f in F)


def source_flags(e):
    F = []
    if (e["htr_quality_score"] or 5) <= 2:
        F.append({"flag": "src_quality", "detail": "轉寫品質 %s" % e["htr_quality_score"]})
    if json.loads(e["illegible"] or "[]"):
        F.append({"flag": "src_illegible", "detail": "；".join(x["text"] for x in json.loads(e["illegible"]))})
    if e["type"] == "day" and e["model_date"] and e["model_date"] != e["normalized_date"]:
        F.append({"flag": "src_date", "detail": "模型讀出 %s" % e["model_date"]})
    return F


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inv"); ap.add_argument("--retry", action="store_true"); ap.add_argument("--batch", action="store_true"); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    c = db()
    rows = [dict(r) for r in c.execute("SELECT * FROM entries WHERE inv_nr=? AND zh_hant_translation IS NOT NULL ORDER BY seq", (a.inv,))]
    res = {e["entry_id"]: check(e, e["zh_hant_translation"], e["jp_translation"]) for e in rows}
    if a.retry:
        import run_stage as rs
        sysp = rs.system("s2")
        ver = "s2r-" + __import__("hashlib").sha1(sysp.encode()).hexdigest()[:8]
        RF = set(filter(None, __import__("os").environ.get("RETRY_FLAGS", "").split(",")))  # RETRY_FLAGS=qa_head_date,qa_short,...: only entries with one of these (Claude 2026-12-08)
        IDS = __import__("os").environ.get("RETRY_IDS")  # RETRY_IDS=file: only these entry ids (Claude 2026-12-08)
        IDS = set(open(IDS, encoding="utf-8").read().split()) if IDS else None
        todo = [e for e in rows if (e["entry_id"] in IDS if IDS is not None else (bool(RF & {f["flag"] for f in res[e["entry_id"]]}) if RF else severity(res[e["entry_id"]]) >= 3))]
        print("retry", len(todo), flush=True)
        cost = [0.0, 0]

        def ask(e):
            e["marked"] = rs.marked(e)
            return rs.user("s2", [e]) + "\n\n上一次的譯文有這些問題，這次逐項改正（核對後確實沒錯的不用改）：\n- " + "\n- ".join(f["detail"] for f in res[e["entry_id"]])

        def one(e):
            try:
                u = ask(e); take(e, *gemini(rs.system("s2", [e]), u, rs.SCHEMA["s2"]))  # only the glossary rows this entry can use, as in stage 2 (the whole table made a request ~150k tokens) (Claude 2026-12-08)
            except Exception as ex:
                print(e["entry_id"], "FAILED", str(ex)[:150], flush=True)

        def take(e, js, info, batch=None):
            x = next((x for x in (js or {}).get("entries", []) if isinstance(x, dict) and x.get("zh_hant_translation") and x.get("jp_translation")), None) if isinstance(js, dict) else None
            with LOCK:
                c.execute("INSERT INTO runs(batch_id,pack_id,stage,model,prompt_version,entry_ids,raw_response,result,input_tokens,cached_tokens,output_tokens,seconds) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                          (batch, e["entry_id"] + "+retry", "s2", MODEL, ver, json.dumps([e["entry_id"]]), info["text"], "ok" if x else info["finish"], info["in"], info["cached"], info["out"], info["secs"]))
                cost[0] += usd(MODEL, info["in"], info["cached"], info["out"], batch)
                if x:
                    x["zh_hant_translation"], x["jp_translation"] = tidy(x["zh_hant_translation"], x["jp_translation"])
                    f2 = check(e, x["zh_hant_translation"], x["jp_translation"])
                    x.setdefault("new_entities", [])
                    if severity(f2) < severity(res[e["entry_id"]]):
                        res[e["entry_id"]] = f2; cost[1] += 1
                        c.execute("UPDATE entries SET zh_hant_translation=?,jp_translation=?,new_entities=? WHERE entry_id=?",
                                  (x["zh_hant_translation"], x["jp_translation"], json.dumps(x["new_entities"], ensure_ascii=False), e["entry_id"]))
                c.commit()
        if a.batch:
            job = ROOT / "data/03_batches" / ("retry-%s.job" % a.inv)
            byid = {e["entry_id"]: e for e in rows}
            _, R, name, _ = run_batch(job, lambda: ("retry-" + a.inv, {e["entry_id"]: (lambda u: batch_body(rs.system("s2", [e]), u, rs.SCHEMA["s2"]))(ask(e)) for e in todo}, {}))
            for k, r in R.items():
                if k in byid:
                    take(byid[k], *parse(r), name)
            if name:
                batch_done(job, name)
        else:
            with ThreadPoolExecutor(a.workers) as ex:
                list(ex.map(one, todo))
        print("improved %d of %d, USD %.3f" % (cost[1], len(todo), cost[0]))
    cnt, st = collections.Counter(), collections.Counter()
    for e in rows:
        F = res[e["entry_id"]] + source_flags(e)
        ok = severity(res[e["entry_id"]]) < 3 and not source_flags(e)
        st["qa_passed" if ok else "needs_review"] += 1
        for f in {f["flag"] for f in F}:
            cnt[f] += 1
        c.execute("UPDATE entries SET qa_flags=?, status=? WHERE entry_id=?", (json.dumps(F, ensure_ascii=False), "qa_passed" if ok else "needs_review", e["entry_id"]))
    c.commit()
    print(dict(st), dict(cnt.most_common()))


if __name__ == "__main__":
    main()
