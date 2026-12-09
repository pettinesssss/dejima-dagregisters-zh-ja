# 荷蘭商館長日記 AI 直譯初稿（正體中文・日文）

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24990092.svg)](https://doi.org/10.5281/zenodo.24990092)

[日本語](README.ja.md) ｜ [English](README.en.md)

日本平戶、出島荷蘭商館的商館長日記（荷蘭國家檔案館 1.04.21「Nederlandse Factorij in Japan」），1633 年到 1860 年，共 204 卷、61,855 條，全部譯成正體中文和日文。

> **這是 AI 輔助直譯初稿，未經人工校訂。** 引用前請對照荷蘭語原件。每條都附原圖連結。

## 裡面有什麼

| 目錄 | 內容 |
| :--- | :--- |
| `zh_hant_full/年/年-月.md` | 正體中文譯本，按年月分檔 |
| `jp_gap/年/年-月.md` | 日文譯本，同上；附和曆日期 |
| `data/entries.jsonl.gz` | 逐條資料：卷號、掃描頁、日期、機器轉寫原文、AI 校正後的荷蘭語、中文、日文、質檢標記 |
| `glossary/glossary_trilingual.tsv` | 荷蘭語拼寫（含異寫）─正體中文─日文專名表，約 1,800 行 |
| `pipeline/` | 做這份譯本的全部程式和提示詞 |

**PDF**：中文、日文各一本，按年月排好、帶書籤，在[版本附件](https://github.com/pettinesssss/dejima-dagregisters-zh-ja/releases/latest)下載（只收譯文，不收荷蘭語原文）。

每條開頭寫著日期、卷號、掃描頁和「查看原圖」連結（國家檔案館網站）。

## 怎麼做出來的

1. **機器轉寫**：開源的 Loghi，配 GLOBALISE 公開的十七、十八世紀荷蘭東印度公司手寫體模型（GLOBALISE Loghi HTR Model, August 2023）。
2. **改錯**：大型語言模型對照專名表修正機器轉寫的錯字，改動都記下來，原文不覆蓋。
3. **翻譯**：Gemini 3.8 Flash 譯了約 31,500 條，GPT Terra 約 30,400 條。每個檔的開頭寫明用了哪個模型，每條用哪個記在資料的 `translation_model` 欄。
4. **審校**：GPT Sol 對照荷蘭語審譯文，再按規則採納；自動質檢查日期、數字、專名、漏譯。
5. **人名考證**：日本人名用 Gemini、GPT 多家模型上網查證，和專名表註釋的身分、年份對得上才採用。

## 已知問題

- **待人工核對**：13,469 條自動質檢沒過（資料裡 `status` 是 `needs_review`，`qa_flags` 寫原因）。多半是日期、貨單行數對不上的誤報，但也有真錯。
- 約 428 個日本人名沒定字，保留原拼寫。
- 機器轉寫會把貨幣記號（兩、千）認成數字，貨單數目可能有錯，請看原圖。
- 第 126、131 卷墨暈頁由看圖模型重讀，仍有「字跡不清」。
- 沒譯的部分：第 53 卷第 141–231 張（東京航海日誌，墨暈）；第 123 卷 1712 年 1–5 月約 30 天併在前一天；第 205 卷卷首 Ricard 私人記錄（第 1–73 張）；第 249 卷 1833-10-31 至 11-02（被紙條蓋住）。
- 第 58、194–196、208 卷是別卷的抄本，跳過。1730-10-03 至 10-30 原件沒有日記。

發現錯誤歡迎開 Issue 或 Pull Request（修專名表、補人工校註都可以）。

## 許可

- 譯文、資料、專名表：[CC BY 4.0](LICENSE)
- `pipeline/` 裡的程式：[MIT](pipeline/LICENSE)
- 原件：荷蘭國家檔案館 1.04.21，檔案館註明「完全公開」「沒有著作權上的限制」。本倉庫不轉存原圖，只放連結。

## 引用

請同時引用本資料集和原件。本資料集：pettinesssss (2026). *Dagregisters of the Dutch Factory in Japan (1633–1860): AI-assisted draft translations into Traditional Chinese and Japanese*. Zenodo. https://doi.org/10.5281/zenodo.24990092 （各版本共用；v1.0.0 是 10.5281/zenodo.24990093）

原件：

> Nationaal Archief, Den Haag, Nederlandse Factorij in Japan, nummer toegang 1.04.21, inventarisnummer …
