"""entries -> output/: monthly Markdown (zh, jp), one HTML reader with search, trilingual FTS5 search database.
usage: python build_exports.py 068"""
import html, json, re, sqlite3, sys
from common import ROOT, db
from wareki import load
inv = sys.argv[1]
WD, JWD = "一二三四五六日", "月火水木金土日"
import datetime as dt
wk = load()
OUT = ROOT / "output"
LOG = json.loads((ROOT / "config/absence_log.json").read_text(encoding="utf-8"))
AI = "Gemini 3.8 Flash" if int(sys.argv[1]) < 132 else "GPT Terra"
INS = {i: (q["zh"], q["jp"]) for q in json.loads((ROOT / "config/inserted_log.json").read_text(encoding="utf-8")).values() for i in q["ids"]}  # other diaries copied into the volume (the riding master in Edo, ...)
E = [dict(r) for r in db().execute("SELECT * FROM entries WHERE inv_nr=? ORDER BY seq", (inv,))]
NAME = {"title": "卷首", "list": "附錄：唐船貨單"}
FLAG = {"qa_simplified": "簡體字", "qa_failed_number": "數字對不上", "qa_term": "專名沒照表", "qa_name": "人名船名沒照表", "qa_head_date": "開頭日期不符", "qa_short": "可能漏譯", "qa_mark": "譯文有標記",
        "qa_empty": "沒有譯文", "src_quality": "原文轉寫差", "src_illegible": "原文有讀不通的字", "src_date": "日期存疑"}


def title(e, jp=False):
    if not e["normalized_date"]:
        return NAME[e["type"]] + "（掃描 %d）" % e["scan_start"]
    d = dt.date.fromisoformat(e["normalized_date"])
    log = LOG.get(e["inv_nr"].zfill(3)) and e["entry_id"] in LOG[e["inv_nr"].zfill(3)]  # kept on Deshima while the chief was away to Edo
    w = wk.get(e["normalized_date"], "").replace("暦1年", "暦元年").replace("治1年", "治元年")
    if not jp:
        w = w.replace("応", "應").replace("暦", "曆")
    return "%s（%s）%s" % (d, JWD[d.weekday()] + "曜" if jp else "星期" + WD[d.weekday()], (w and "｜" + w) + (log and ("｜商館長参府中の出島留守日誌" if jp else "｜館長赴江戶期間的出島留守日誌") or INS.get(e["entry_id"], ("", ""))[jp]))


def scan(e):
    return "1.04.21 inv.%d, scan %d%s" % (int(e["inv_nr"]), e["scan_start"], "–%d" % e["scan_end"] if e["scan_end"] != e["scan_start"] else "")


def dutch_marks(e, fmt):
    lines = e["raw_htr"].split("\n")
    by = {}
    for c in json.loads(e["corrections"] or "[]"):
        by.setdefault(c["line"] - 1, []).append(c)
    out = []
    for i, l in enumerate(lines):
        spans = sorted((l.index(c["from"]), c) for c in by.get(i, []) if l.count(c["from"]) == 1) if i in by else []
        s, p = "", 0
        for a, c in sorted(spans, key=lambda x: x[0]):
            if a < p:
                continue
            s += fmt(l[p:a]) + "〔" + fmt(c["from"]) + " → " + fmt(c["to"]) + "〕"
            p = a + len(c["from"])
        out.append(s + fmt(l[p:]))
    return "\n".join(out)


DATES = [e["normalized_date"] for e in E if e["normalized_date"]]
months = {}
for e in E:
    months.setdefault(e["normalized_date"][:7] if e["normalized_date"] else ("0-卷首" if e["type"] == "title" else "9-附錄"), []).append(e)
for key, es in months.items():
    if key[:2] in ("16", "17", "18"):  # a month can be spread over two inventories: write it from all of them
        es = [dict(r) for r in db().execute("SELECT * FROM entries WHERE substr(normalized_date,1,7)=? AND zh_hant_translation IS NOT NULL ORDER BY normalized_date, inv_nr, seq", (key,))]
    for jp, base in ((False, "zh_hant_full"), (True, "jp_gap")):
        y = key[:4] if key[:2] in ("16", "17", "18") else DATES[-1][:4] if key[0] == "9" else DATES[0][:4]
        f = OUT / base / y / ((key if key[:2] in ("16", "17", "18") else "inv%s-%s" % (inv, key[2:])) + ".md")
        f.parent.mkdir(parents=True, exist_ok=True)
        T = ["# 荷蘭商館長日記 %s（1.04.21 第 %s 卷）" % (key if key[:2] in ("16", "17", "18") else key[2:], "、".join(sorted({str(int(e["inv_nr"])) for e in es}))), "",
             "> AI 輔助直譯初稿（機器轉寫 + %s），未經人工校訂。" % AI if not jp else "> AI による直訳の初稿（機械翻刻 + %s）。未校訂。" % AI, ""]
        for e in es:
            fl = sorted({FLAG[x["flag"]] for x in json.loads(e["qa_flags"])})
            T += ["### %s ｜ %s（[%s](%s)）" % (title(e, jp), scan(e), "原画像" if jp else "查看原圖", e["image_url"]), "",
                  (e["jp_translation"] if jp else e["zh_hant_translation"]) or "（未譯）", ""]
            if fl and not jp:
                T += ["*自動檢查：%s*" % "、".join(fl), ""]
            T += ["<details><summary>%s</summary>" % ("原文（機械翻刻。〔〕内は AI による推定修正）" if jp else "原文（機器轉寫，〔原樣 → 改成〕為 AI 推斷的改動）"), "",
                  "<pre>" + dutch_marks(e, html.escape) + "</pre>", "</details>", ""]
        f.write_text("\n".join(T), encoding="utf-8")

# search database (trigram index: substring search in Chinese, Japanese and Dutch)
p = OUT / "search_db/search.sqlite"
p.parent.mkdir(parents=True, exist_ok=True)
s = sqlite3.connect(p)
s.execute("CREATE VIRTUAL TABLE IF NOT EXISTS t USING fts5(entry_id UNINDEXED, date UNINDEXED, scan UNINDEXED, url UNINDEXED, raw_htr, corrected_dutch, zh, jp, tokenize='trigram')")
s.execute("DELETE FROM t WHERE entry_id LIKE ?", ("inv%s%%" % inv,))
s.executemany("INSERT INTO t VALUES(?,?,?,?,?,?,?,?)", [(e["entry_id"], e["normalized_date"], e["scan_start"], e["image_url"], e["raw_htr"], e["corrected_dutch"], e["zh_hant_translation"], e["jp_translation"]) for e in E])
s.commit()

NOTE = json.loads((ROOT / "config/volume_note.json").read_text(encoding="utf-8")).get(inv, "")  # one line about this volume under the title of the web page

# HTML reader
cards = []
for key, es in months.items():
    cards.append('<h2 id="m%s">%s</h2>' % (key, key if key[:2] in ("16", "17", "18") else key[2:]))
    for e in es:
        fl = json.loads(e["qa_flags"])
        badge = "".join('<span class="f" title="%s">%s</span>' % (html.escape(x["detail"], True), FLAG[x["flag"]]) for x in fl) if e["status"] == "needs_review" else ""
        cards.append('<article class="%s"><h3>%s <small><a href="%s" target="_blank">原圖 %d</a></small>%s</h3><div class="two"><p lang="zh-Hant">%s</p><p lang="ja">%s</p></div>'
                     '<details><summary>荷蘭語原文</summary><pre>%s</pre></details></article>' % (
                         e["status"], title(e), e["image_url"], e["scan_start"], badge, html.escape(e["zh_hant_translation"] or "（未譯）"),
                         html.escape(e["jp_translation"] or "（未譯）"), dutch_marks(e, html.escape)))
nav = " ".join('<a href="#m%s">%s</a>' % (k, k if k[:2] in ("16", "17", "18") else k[2:]) for k in months)
HTML = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>第 %d 卷 中日對照</title><style>
body{font-family:"Microsoft JhengHei","Yu Gothic",sans-serif;margin:0 auto;max-width:1280px;padding:0 18px 60px;background:#faf9f6;color:#222}
header{position:sticky;top:0;background:#faf9f6;padding:10px 0;border-bottom:1px solid #ccc;z-index:2}header a{margin-right:8px;font-size:13px}
input[type=search]{font-size:16px;padding:6px 10px;width:340px}label{margin-left:14px;font-size:14px}#n{margin-left:12px;color:#777}
article{background:#fff;border:1px solid #ddd;border-radius:6px;padding:8px 16px;margin:10px 0}h2{margin-top:34px}h3{margin:4px 0;font-size:16px}small a{font-weight:normal;font-size:13px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:24px}.two p{white-space:pre-wrap;line-height:1.75;margin:6px 0;font-size:15px}
.f{background:#fde7c8;border-radius:3px;font-size:12px;font-weight:normal;padding:1px 6px;margin-left:6px;cursor:help}pre{white-space:pre-wrap;font-size:13px;color:#444}summary{font-size:13px;color:#777;cursor:pointer}mark{background:#ffe066}
@media(max-width:800px){.two{grid-template-columns:1fr}}</style>
<header><input type="search" id="q" placeholder="搜中文、日文或荷蘭語，例如 隱元、珊瑚、Jedo"><label><input type="checkbox" id="r"> 只看自動檢查標出來的</label><span id="n"></span><br>%s</header>
<h1>荷蘭商館長日記 第 %d 卷（%s 至 %s）中日對照</h1>
<p>AI 直譯初稿，沒有經過人工校訂。左中文、右日文；點「荷蘭語原文」看機器轉寫，〔原樣 → 改成〕是 AI 推斷的改動。橙色標籤是自動檢查標出來的，滑鼠停在上面看原因。</p>
%s%s<script>
const A=[...document.querySelectorAll('article')],q=document.getElementById('q'),r=document.getElementById('r'),n=document.getElementById('n');
const T=A.map(a=>a.textContent.toLowerCase());let t;
function go(){const k=q.value.trim().toLowerCase();let c=0;A.forEach((a,i)=>{const s=(!k||T[i].includes(k))&&(!r.checked||a.classList.contains('needs_review'));a.style.display=s?'':'none';c+=s});n.textContent=c+' 條'}
q.oninput=()=>{clearTimeout(t);t=setTimeout(go,150)};r.onchange=go;go()</script></html>"""
(OUT / ("第%d卷_中日對照.html" % int(inv))).write_text(HTML % (int(inv), nav, int(inv), DATES[0], DATES[-1], NOTE and "<p>%s</p>" % html.escape(NOTE), "\n".join(cards)), encoding="utf-8")
print("months", list(months), "entries", len(E), "untranslated", sum(not e["zh_hant_translation"] for e in E))
