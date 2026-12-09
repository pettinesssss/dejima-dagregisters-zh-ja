# 一卷的步驟（第 90 卷起，Claude 用）
1. `peek.py NNN 1-15 9` 找正文第一張；`cfg.py text_x NNN 左,右,右頁右界`（左欄提要和正文分開的卷）；`cfg.py skip NNN 1-15`。
2. `ingest.py NNN 開始 結束 首掃描 末掃描 "zzzz" --geom --margins`；`first_day.py NNN`；（安靜日多的卷 `merge_quiet.py`）；`hidden2.py NNN` 查漏切；改法寫進 `config/edit_days.json`，跑 `edit_days.py NNN`。
3. `load_db.py NNN`；`sol_numbers.py NNN`（GPT Sol 看原圖讀錢數）；`run_stage.py s1 NNN --batch`；`after_s1.py NNN`。
4. `names.py NNN` 列新人名，寫 `data/04_reference/terms_NNN.json`，`terms_for.py` 補進附錄。
5. `run_stage.py s2 NNN --batch`；`qa_validator.py NNN`；`sol_review.py NNN > data/05_sol/reviewNNN.txt`；`apply_review.py NNN list`，逐條核，`apply_review.py NNN no=... sure=2`。
6. `leftover.py`、`jpchars.py`、`kana.py`；`qa_validator.py NNN`；`price_check.py`、`build_exports.py`。
正則表達式別寫在 Bash 的 heredoc 裡（反斜杠會丟），用寫檔案的工具。
各卷起止日在 `C:\NTH\資料\1.04.21_日記各卷掃描張數_2026-12-01.tsv`。185 起很多卷「Met dubbel」（附副本），只譯一份。
轉寫排隊：90–109 之後自動接 110–249、1613–1624、53–67（後台任務等第 109 卷做完才發起；會話重啟後要看 WSL 裡 `systemctl --user status nth-many` 還在不在，不在就用 `transcribe_many.sh` 重新排沒做的卷，並留一個 `wsl.exe -- sleep infinity` 撐著）。
2026-12-31 前先把全部卷的改錯、翻譯提交完；Sol 審譯文和手工改錯可以放到 1 月。
人名統一考證放在全部譯完以後（製作人 2026-12-02 定）：先查奉行、老中、大目付、町年寄、通詞世家，查不到的保留原拼寫；定字後用腳本在各卷替換、重新匯出，不重譯。
第 91 卷起的簡化步驟：`open.sh NNN` 看版面 → `split.sh NNN 起 止 首 末 text_x skip` → `ops.py NNN` 補改 → `vol_a.sh NNN`（入庫、Sol 讀錢數、改錯、人名）→ `t.py NNN` 補詞條 → `vol_b.sh NNN`（翻譯、質檢、Sol 審）→ 看 `brief.py` 的數字和人名 → `vol_c.sh NNN 不收的序號`。

**2026-12-03: stage 2 sends only the glossary rows a pack can need** (`src/pick_terms.py`; before that the whole table, 50,000 tokens, went with every pack, and a big volume was over the limit of 3 million tokens by itself). Waiting jobs queue first come, first served (`data/03_batches/*.wait`). Old script: `data/run_stage_before_1203.py`. `tools/ps.ps1` shows what is running, `tools/stopvol.ps1 NNN` stops a chain (only while no `.job` exists).
`tools/look.sh NNN`：新卷第一眼（頁首、欄位、頁數）；`tools/gaps.py NNN`：缺的日子可能從哪一行開始。`python tools/dupscan.py NNN`：查檔案館把同一頁拍了兩遍的地方（相鄰掃描有同樣的行），有就在切分前把重的那張從 02_parsed_entries 裡拿掉。

星期寫在正中、日號寫在頁邊的卷（第 128 卷起，看 look.sh 的樣頁）：先跑 `wday.py NNN 開始 首掃描 末掃描 write`（按星期順序和頁邊日號定日期，把標題改成「Maandag 24=e d=o」，原件留在 `inv NNN_orig`），再照常 `cutlook.sh`，切完留守日誌後 `headonly.py NNN` 把只有標題的安靜日併進下一條。

## 墨暈卷（126、131）
1. `data/reread/crop.py NNN 首 末` 把掃描裁成每頁五條圖；Opus 子代理照 `data/reread/prompt.md`（126）或 `prompt131.md` 讀，每頁一個 txt 放 `data/reread/NNN/out/`（制作人 2026-12-03 要的）。
2. 全部交齊後 `python tools/reread_put.py NNN` 換進轉寫（機器原檔留在 `data/01_raw_htr/invNNN_machine`），再照平常步驟 `cutlook.sh`；text_x 要兩種頁都合用（重讀頁正文在 0.155／0.530，頁邊在 0.020／0.850）。重讀的頁 `sol_numbers.py` 按機器行位裁圖會對不上，第一道之前把這些頁排除或不用它的讀數。
3. 譯完查譯文裡有沒有漏下 `[?]`。

**`sol_illegible.py NNN`（2026-12-03 夜加，`vol_a.sh`、`vol_a2.sh` 裡自動跑，在改錯之後、翻譯之前）**：Terra 說看不清的行，讓 Sol 照掃描圖再讀一次，字母像六成以上就直接當作改正放進去；不花 OpenAI 的錢。模型對照用 `python tools/compare.py 127 130 132`。
**2026-12-03 夜：`--batch` 現在走 OpenAI Flex（同價，一卷一道約 5 分鐘）**。每包回答存在 `data/03_batches/flex-*.jsonl`，斷了再跑同一條命令接著做；429 自動等，超時的包不重發、留給下一次跑。`OPENAI_BATCH=1` 走回批量接口。已經入庫、Sol 已讀錢數的卷用 `tools/vol_a2.sh NNN` 代替 `vol_a.sh`。
- `mkcut.py NNN 首日 次日`：第二個日期填「拆完以後第一個不動的日子」，填遲了會把中間的日子併掉（139 卷踩過，`data/invNNN_before_cut.json` 可恢復，並清空 `config/absence_log.json` 那一卷）。

**第 170 卷起的切分（星期寫在正中、中間夾留守日誌的卷，2026-12-04）**
1. `textx_left.py NNN 首-末`；`wday.py NNN 開始日 首 末 > data/wdNNN.txt` 試跑；`sheet.py` 看圖找留守日誌的起止，再 `wday.py NNN 開始日 首 末 起-止 write`（左頁 y/2、右頁 0.5 + y/2，如 `28.22-35.755`；跳過段對了，末條正好落在卷末日期）→ `cutlook.sh NNN 開始 末日 首 末 左中位,右中位` → `headonly.py NNN` → 複製 parsed 為 `data/invNNN_raw_cut.json` → `elist.py NNN`、`python data/ln_dump.py NNN 起日 止日`（按行號列）。
2. `recut.py NNN data/spNNN.txt step1`：旅途跳週的日子和留守日誌按「源日期:行號」重排。格式見檔頭，例 `data/sp172.txt`。同一條取幾段要寫成 `03-08:7-18 03-08:21-39`，別用逗號接。
3. `group.py NNN < data/grNNN.txt`：括號合寫的安靜日；整張貨單也可以當「同一天」一條重寫（首日＝末日），省得逐行改。
4. `fincut.py NNN 首日 末日`（先寫 `data/fxNNN.txt` 改行；只跑一次，跑後行號會變；頁邊行的號要重看，group 會去掉頁眉）→ 備份 `config/absence_log.json` → `recut.py … step2` 插入留守日誌並登記。
5. 貨單數字：`cols.py NNN 41L 41R 42L` 把數字欄並排放大。上下文：`python data/cx.py NNN "正則" 寬度`（譯後才能用）。
- Sol 第二遍認數常把對的改壞：改錯以後、翻譯以前看 `numsheet.py NNN`，改回（例 `data/fixnum170.py`）。
- AUTO 行會把肥後（Figos）認成肥前、御醫（Keijsers Doctoren）認成御用商人、Moets（陸奧）認成大村；`unauto.py` 去掉。附錄裡 `Cosemon` 是 1698 年的銀庫主管，1760 年前後的是吉雄幸左衛門，譯後要手改；`Sojemon` 同理（楢林重右衛門）。
- `fxNNN.txt` 裡一行寫「甲 // 乙」＝拆成兩行（漏掉的貨單行、標題和正文黏在一起時用）。
- **第 174 卷起改行號的順序（省事）**：`recut.py … step1` 之後先 `bjfix.py NNN dump 起 止` 看全卷，把所有改行寫進 `data/bjNNN.txt` → `bjfix.py NNN`（可重跑，總從備份開始；`> 新日子 舊日子:4-5,7` 把幾行拆成單獨一天）→ 再 `group.py` → `fincut.py`（不用 fx 檔）→ `step2`。留守日誌那段的錯字用 sp 檔的 `=` 行改。

- 看数字：`python tools/zoom.py NNN 35R:.22-.30 36L:.14-.2 [x0 x1]` 把几块放大叠成 `data/look/zoom.jpg`，分 1/8/4/5 用。
- 改错跑完看 `numsheet.py` 的图，第二遍认数改坏的用 `python tools/numback.py NNN "日期 现在的字=原来的字" …` 改回。
- 寫完 `spNNN.txt`、`bjNNN.txt` 後、跑 vol_a 前，先跑 `python tools/bjcheck.py NNN`：新字比較像旁邊那行的就是改錯了行（175 卷盖掉過五行原文）。

第 176 卷起加的三个小工具：
- `python tools/mkbj.py NNN 起始年`：把 `data/mkNNN?.txt` 的手改并成 `data/bjNNN.txt`，并列出改后和原行不像的（大多是行号错位，逐条看）。
- `python tools/lz.py NNN 02-11:20 02-11:65-66`：按“日期:行号”裁出手稿里那一行，带转写，存 `data/look/lz.jpg`。
- `python tools/pg.py NNN 45R:.68-.98 50L:.05-.4 [缩放]`：几块页面拼一张，存 `data/look/pg.jpg`。
- `mkbj.py` 认 "MM-DD"，十月在两年里都有时第一年的十月写全 "1767-10-21"。写完跑 `python data/bjview.py NNN`，原行和改后并排，逐条过一遍。
- `python tools/crops.py NNN 37L:.3-.65 34R:.7-.9 …`：任意几块拼两列，存 `data/look/crops.jpg`。
- `python data/gl.py 词 词`：查总表里已经有哪些行。
- 重拍页（`dupscan.py` 报 same lines 几乎全同）：原 xml 移到 `data/01_raw_htr_dup/`，原处放一份去掉 TextLine 的空 xml，张号不变。
- `python data/speq.py NNN`：查 `spNNN.txt` 里 `=` 行有没有改错行（新旧不像的列出来）。mk 档里写 `> 新日子 旧日子:行-行,行`：把几行拆成单独一天，或挪到已有那天末尾。

**第 184 卷起：旅途段自动重切（Claude 2026-12-05）**
- `python tools/mksp.py NNN 年 旅途起 旅途止 旅途前一日 日志起 日志止 日志前一日 [日子:行号] [括号段,…]`：旅途和留守日志都按行首「星期＋日子」重认日期，写 `data/spNNN.txt`，接着 `recut.py … step1`。起止都是 raw_cut 里的（错的）标签；`日子:行号` = 留守日志从旅途最后那条的第几行开始；括号段只给留守日志（如 `03-10..03-13`），合写的安静日并成一条。跑完看列表里有没有缺日、`!!` 提示，再 `speq.py`。例：185 卷 `mksp.py 185 1775 02-15 02-26 02-14 02-27 06-11 02-13 02-26:10 02-23..02-25,…`。
- `python tools/redays.py NNN 年 起 止 前一日 [write]`：正文别处（如货单挤歪的一段）照同样规则在 raw_cut 里重切，先不带 write 看，再 write，之后才跑 mksp/recut。
- 「Met dubbel」的卷：副本那几张的 xml 拷到 `data/01_raw_htr_dup/invNNN/`，原处去掉 TextLine（185 卷副本是扫描 91–142）。

- 187 起 mksp.py 又改了三处（Claude 2026-12-05）：留守日志里行首的小写星期（"woensdag."、"- - - sondag"）也算日头，后面跟 "den 30" 的不算；分组范围里转写丢了日头的那天照样算进这一组；旅途里只有日头没有字的那天，和下一天合成一条（"Vrijdag 4 / Saturdag 5 ..." → 04-04..04-05），合错的直接改 spNNN.txt 再跑 step1。
- 正文里"空着的星期日头 + 下一天的日头"：空的那天属于前一天的"无事"那句（原件是括号）。做法见 `data/pre187.py`（在 bjfix 之后改 before_join，再把那几天写进 grNNN.txt）。
- 188 起（Claude 2026-12-05）：`wday.py` 加了 `shift=起..止`（那段写日记的人星期写早了一天，188 卷参府 3 月中到 5 月 16 日），写回的日头用实际星期名。`mksp.py` 前面加 `MKSP_NUM=1` 时，留守日志按"星期加日子一起算最省的日期序列"定日（和 wday.py 同一套算法），适合日子写得齐、星期偶有错的日志；同星期连着两个日头、前一个还没字的，算同一天。正文里漏认的 "Zaturdag." 这类日头直接在 raw_cut 里改（188 见对话记录）。
- 卷末的留守日志重抄（188 卷扫描 77、81–114）：cutlook 照常切到最后一张，切完把扫描 81 以后的条目按扫描拆成不带日期的 list 条目（同 184 卷），见 `data/inv188_before_app.json` 前后对比。

**第 189 卷起（Claude 2026-12-05）**
- 189–192 卷：参府期间的留守日志在正文里抄了一份（参府记事后面），卷末又抄了一份；卷末那份（和 191 的整本副本）用 `python tools/stripdup.py NNN 首-末` 拿开（xml 拷到 `data/01_raw_htr_dup/`，原处去掉行），只用正文里那份。留守日志在正文里的起止用 sl.py 找"Dagelijkse aanteekening"和"was geteekend"。
- wday 写的标题号在参府段常常错（它数星期时滑了），mksp 认这些号：错了就在 raw_cut 里把那行改成真日子（例 191 的 "Maandag 9=e d=o" → "Zaturdag 14=e d=o"，文字里的日号才是对的）。
- `python tools/fixheads.py NNN`：recut step1 之后在 before_join 上跑，把每条的 "Woensdag 19=e d=o" 改成和条目日期一致；最后再对 `data/02_parsed_entries/invNNN.json` 跑一次。**别在 mksp 之前跑**（那时参府段标题上的是真日子，raw 标签是错的）。
- 留守日志结束那天，卷长签名（was geteekend）之后的字是馆长自己的：在 spNNN.txt 里把这几行从 "L 日子" 挪到正文同一天（例 sp192 的 05-27）。

**第 53、54 卷（1630 年代平户日记，Claude 2026-12-06）**：`tools/dcol.py` 加 `DCOL_OLD=1`（日子写成 "Adij 6=en d=o" 在正文行首，月份看页头或正文里写的月名，没写的用 `@` 行补；用法见 dcol.py 开头）。整卷重切：`bash data/run053.sh` 再 `python data/post053.py write`（主日记、两段江户笔记 053c/053v 插回并登记 absence_log、1638 年后抄本 053k 接在后面）。第 54 卷原件破损又装订错乱，全文在 53 卷后抄本里（53 卷扫描 232R–298），54 卷只切了 1637-12-28..31。53 卷 141–231 的东京（Tonkin）航海日志墨晕严重，没切。

**第 55、56 卷（1639–1642 平户、长崎日记，Claude 2026-12-06）**：照 53 卷做。55 卷 `bash data/run055.sh` 再 `python data/post055.py write`：主日记加三段平行日记（1639 年 Caron 参府 055c、1640 和 1641 年馆长去江户时 Elseracq 在平户记的 055e、055f），插回主日记、登记 absence_log；扫描 72 是 71 的重拍，去掉；40 左页墨晕，12 月 4–8、9–12 日两组是看图定的。56 卷一份到底（含 1641-12 到 1642-03 参府），`bash data/run056.sh`。dcol.py 的 `~` 行现在可以整段换行首（`~ 13 L .467 10__21 10 11`，`_` 代空格，按机器规整后的写法），找不到时 NOT FOUND 会列出那里各行规整后的样子。
57 卷（1642-10 到 1644-11）：`bash data/run057.sh` 再 `python data/post057.py write`。主日记是 Overtwater 的（到 1643-08-01），接 Van Elseracq 的长崎日记（1643-08-02 起）；Van Elseracq 从巴达维亚经东京来日本的航海日记（1643-04-24..07-31）连同他日记开头的标题和 08-01 当平行日记 057v 插在主日记 08-01 后面。dcol.py 的 OLD 行首前缀现在也认 "Den 28en do:"。
58 卷跳过：Van Elseracq 1643-11-08 到 1644-10 的日记另一份抄本，逐字和 57 卷 26R–123 那段一样（Claude 2026-12-06 对过 1644-08-04、05），同 194–196 的处理。后面各卷切之前先对一下是不是前一卷的抄本。
59 卷（1644-11-24 到 1646-10-27，Overtwater 接 Reijnier van Tzum）：`bash data/run059.sh`。Overtwater 的日子只写"25."、"den 19."，后面没有 d=o，dcol.py 新加 `DCOL_LOOSE=1`：行首数字后跟一个字（不是 stx、cattij、teijl 这类数量单位，单位表在 dcol.py 的 UNITS）也算日子。卷末货单里的数字会被当日子，用 `*` 去掉。
60 卷（Willem Verstegen，1646-10-28 到 1647-10-10）：`bash data/run060.sh` 再 `python data/post060.py write`。他去江户的日记（20–62）是主日记，同时在长崎记的那份（14R–19，装在旅途日记前面，没有标题）当平行日记 060e 插在 1647-03-21 后面。
61 卷（Frederick Coyett，1647-11-03 到 1648-12-08）：`bash data/run061.sh` 再 `python data/post061.py write`（只把开头的标题条改成 title）。日子写"11:""17=e""5e:"，用 DCOL_LOOSE（这卷起 LOOSE 也认数字后带 =e、e:、en）；卷末商人货单里的数字用 `*` 去掉，29 左页的月份用 `@` 定。
62 卷（Dirck Snoecq，1648-12-09 到 1649-11-05）：`bash data/run062.sh`，一份到底，没有手改。被丢掉的几个日子（29L 22、31L 9 等）字留在前一天里。
63 卷（Anthonio van Brouckhorst，1649-11-05 到 1650-10-25，246 条，会话 dejima-cut-63-67 切）：`bash data/run063.sh` 再 `python data/post063.py write`。一份到底，参府在主日记里。手改约 45 行在 `data/dcol063_main.txt`（行首 Adij 认错、两位日号拆开、Vetimo/Octimo=ultimo、6 月 1–4 日合写）。原件合写的日子合成一条（16 组），没写的日子照缺。小工具：`data/look/heads.py 063 4-12`（列每页可能是日头的行）、`data/look/seq.py 063`（列切好的条目、标跳日）。
**补人名（1613–1624、53 起，Claude 2026-12-06）**：vol_a 以后先跑 `python tools/prune_auto.py NNN write`：names.py auto 把相近拼写挂到词表里旧人名的行上，隔了一两百年几乎都是另一个人（1846 年的 Saksitsiro 植村作七郎被挂成吉雄定次郎），这一步把指向日本人名行的变体从 terms_NNN.json 和附录里拿掉（官名、地名、领主照留）。再用 `t.py NNN` 只补有把握的人（奉行、老中、有名的通词，注"Claude 記憶"），其余保留原拼写，等最后统一考证；然后往 qa_list 加 bNNN。1613–1624、53、54 已这样排了 b。
64 卷（Pieter Aerthemius，1650-10-25 到 1651-11-01，194 条，会话 dejima-cut-63-67 切）：`bash data/run064.sh` 再 `python data/post064.py write`。一份到底，参府在主日记里。日子写"26e Ditto"，没事的日子常不写，跳日是原件如此；手改约 45 行在 `data/dcol064_main.txt`，礼品单、唐船货单里的数字用 `*` 去掉。
65 卷（Adriaen van der Burgh，1651-11-01 到 1652-11-04，361 条，会话 dejima-cut-63-67 切）：`bash data/run065.sh` 再 `python data/post065.py write`。参府在主日记里；扫描 35–36 是 33–34 的重拍，跳过；65R 下半到 67 是长崎留守日志（1652-01-07..03-25），当平行日记 065e 插在 03-28 后面。作者每天写星期，`data/look/wdchk.py`（正文星期对切出的日期）、`data/look/gapfind.py`（缺的日子附近写了那个星期的行）可查。
66 卷（Frederick Coyett 第二任，1652-11-04 到 1653-11-12，270 条，会话 dejima-cut-63-67 切）：`bash data/run066.sh` 再 `python data/post066.py write`。一份到底，参府在主日记里。月初写"December Primo""April Eersten"不带数字，用 `+` 补成 1 日；手改约 40 行在 `data/dcol066_main.txt`。`data/look/miss.py 066` 列算上合写组后还缺的日子。
67 卷（Gabriel Happart，1653-11-10 到 1654-10-31，313 条，会话 dejima-cut-63-67 切）：`bash data/run067.sh`（加 `DCOL_WDPRE=1`：日头写成拉丁星期名加日号加 ditto，"Martis 11e. ditto"，星期名去掉当日头）。dcol 会把行首的 "Martis" 当成页眉上的月份"三月"，所以 `data/dcol067_main.txt` 里每个 Martis 后面加一行 `@` 把月份设回去；没带 ditto 的约 90 个日头用 `~`、`+` 补。`data/look/wd67.py` 从页边读日头，`cmp67.py` 拿来和切出的比，一个不缺。以后别的卷用拉丁星期名也会碰到 Martis 的问题，到时再在 dcol 里修。
- 2026-12-07（Claude）：大批卷补第三道时可先跑 `python tools/autojudge.py NNN ...`，按交接說明「判 Sol 審校意見的習慣」列出不收的序號，再人工看一遍 brief.py：名詞表裡沒有的拼法被它誤當成表內人名時要改回收（例：060 的 van Tzum、067 的 Quiemon、Otta bitsien）。vol_c 報 untranslated 不為 0 時，先查是不是第一道漏了（corrected_dutch 空），補跑 `run_stage.py s1 NNN`、`s2 NNN`、`sol_review.py NNN` 再 vol_c。
