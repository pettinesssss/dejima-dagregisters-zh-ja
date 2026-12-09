# オランダ商館長日記 AI 直訳初稿（繁体字中国語・日本語）

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24990092.svg)](https://doi.org/10.5281/zenodo.24990092)

[正體中文](README.md) ｜ [English](README.en.md)

平戸・出島オランダ商館の商館長日記（オランダ国立公文書館 1.04.21「Nederlandse Factorij in Japan」）、1633 年から 1860 年まで、全 204 冊・61,855 条を繁体字中国語と日本語に訳したものです。

> **AI による直訳の初稿で、人の手による校訂は経ていません。** 引用の際はオランダ語原文と照合してください。各条に原画像へのリンクがあります。

## 内容

| フォルダ | 内容 |
| :--- | :--- |
| `jp_gap/年/年-月.md` | 日本語訳（和暦付き） |
| `zh_hant_full/年/年-月.md` | 繁体字中国語訳 |
| `data/entries.jsonl.gz` | 条ごとのデータ：冊番号、スキャン番号、日付、機械翻刻、AI 校正後のオランダ語、中国語訳、日本語訳、品質チェック結果 |
| `glossary/glossary_trilingual.tsv` | オランダ語綴り（異綴含む）・中国語・日本語の固有名詞表（約 1,800 行） |
| `pipeline/` | 作成に使ったプログラムとプロンプト |

**PDF**：日本語版・中国語版を各一冊、年月順・しおり付きで[リリースの添付ファイル](https://github.com/pettinesssss/dejima-dagregisters-zh-ja/releases/latest)に置いている（訳文のみ、オランダ語原文は含まない）。

## 作り方

1. **機械翻刻**：オープンソースの Loghi と GLOBALISE 公開の VOC 手書き文字モデル（GLOBALISE Loghi HTR Model, August 2023）。
2. **校正**：大規模言語モデルが固有名詞表を参照して翻刻の誤りを直す（変更箇所は記録、原文は上書きしない）。
3. **翻訳**：Gemini 3.8 Flash が約 31,500 条、GPT Terra が約 30,400 条。各ファイルの冒頭に使用モデルを明記し、条ごとのモデルはデータの `translation_model` 欄に記録。
4. **審査**：GPT Sol がオランダ語と照合して訳文を審査し、規則に沿って採否。日付・数字・固有名詞・訳漏れを自動チェック。
5. **人名考証**：日本人名は複数のモデルでウェブ検索し、固有名詞表の注記（身分・年代）と合うものだけ採用。

## 既知の問題

- 自動チェックで要確認とされた条が 13,469（`status` が `needs_review`、理由は `qa_flags`）。誤検出が多いが、本当の誤りもある。
- 日本人名約 428 名は漢字未定のため、原綴のまま。
- 機械翻刻が通貨記号（両・千）を数字と読むことがあり、貨物明細の数値は原画像で確認を。
- 第 126・131 冊の墨のにじんだ頁は画像を読むモデルで再読したが、判読不能箇所が残る。
- 未訳：第 53 冊スキャン 141–231（東京航海日誌）、第 123 冊 1712 年 1–5 月の約 30 日（前日に併合）、第 205 冊冒頭の Ricard 私記（スキャン 1–73）、第 249 冊 1833-10-31〜11-02（貼紙で隠れている）。
- 第 58・194–196・208 冊は写本のため省略。1730-10-03〜10-30 は原本に日記がない。

誤りを見つけたら Issue や Pull Request をお寄せください。

## ライセンス

- 訳文・データ・固有名詞表：[CC BY 4.0](LICENSE)
- `pipeline/` のプログラム：[MIT](pipeline/LICENSE)
- 原本：オランダ国立公文書館 1.04.21（「完全公開」「著作権上の制限なし」と明記）。原画像は転載せずリンクのみ。

## 引用

本データセットと原本を併せて引用してください。本データセット：pettinesssss (2026). *Dagregisters of the Dutch Factory in Japan (1633–1860): AI-assisted draft translations into Traditional Chinese and Japanese*. Zenodo. https://doi.org/10.5281/zenodo.24990092 （全バージョン共通。v1.0.0 は 10.5281/zenodo.24990093）

原本：

> Nationaal Archief, Den Haag, Nederlandse Factorij in Japan, nummer toegang 1.04.21, inventarisnummer …
