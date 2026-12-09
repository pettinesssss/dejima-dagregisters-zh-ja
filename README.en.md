# Dagregisters of the Dutch Factory in Japan — AI draft translations (Traditional Chinese / Japanese)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24990092.svg)](https://doi.org/10.5281/zenodo.24990092)

[正體中文](README.md) ｜ [日本語](README.ja.md)

Machine-assisted draft translations into Traditional Chinese and Japanese of the daily registers (dagregisters) kept by the heads of the Dutch East India Company factory at Hirado and Deshima, Japan — Nationaal Archief, The Hague, archive 1.04.21 *Nederlandse Factorij in Japan*. Coverage: 1633–1860, 204 inventory numbers, 61,855 entries.

> **These are unreviewed AI-assisted literal draft translations.** Check the Dutch original before citing. Every entry links to its scan on the Nationaal Archief website.

## Contents

| Path | Content |
| :--- | :--- |
| `zh_hant_full/YYYY/YYYY-MM.md` | Traditional Chinese translation, one file per month |
| `jp_gap/YYYY/YYYY-MM.md` | Japanese translation, with Japanese calendar dates |
| `data/entries.jsonl.gz` | One record per entry: inventory number, scans, date, raw HTR text, AI-corrected Dutch, Chinese, Japanese, QA status and flags |
| `glossary/glossary_trilingual.tsv` | Dutch spellings (with variants) → Chinese → Japanese glossary of names and terms (~1,800 rows) |
| `pipeline/` | All code and prompts used to produce the edition |

**PDF**: one Chinese and one Japanese volume, in date order with bookmarks, are attached to the [release](https://github.com/pettinesssss/dejima-dagregisters-zh-ja/releases/latest) (translations only, no Dutch text).

## Method

1. **HTR**: open-source Loghi with the GLOBALISE VOC handwriting model (GLOBALISE Loghi HTR Model, August 2023).
2. **Correction**: an LLM corrects HTR errors against the glossary; every change is logged and the raw text is kept.
3. **Translation**: about 31,500 entries by Gemini 3.8 Flash and 30,400 by GPT Terra. Each file header names the model(s); the per-entry model is in the `translation_model` field of the data.
4. **Review**: GPT Sol checks translations against the Dutch; automatic checks for dates, numbers, names and omissions.
5. **Japanese names**: identified via web research by several LLMs; accepted only when consistent with the role and dates in the glossary notes.

## Known issues

- 13,469 entries failed automatic QA (`status = needs_review`, reasons in `qa_flags`); many are false positives, some are real errors.
- About 428 Japanese personal names remain in their original Dutch spelling.
- HTR sometimes reads currency marks as digits; check figures in cargo lists against the scans.
- Ink-damaged pages in inv. 126 and 131 were re-read by a vision model; illegible passages remain.
- Not translated: inv. 53 scans 141–231 (Tonkin ship's journal); about 30 days of Jan–May 1712 in inv. 123 merged into preceding days; Ricard's private notes at the start of inv. 205 (scans 1–73); inv. 249, 1833-10-31 to 11-02 (covered by a pasted slip).
- Inv. 58, 194–196 and 208 are copies of other volumes and were skipped. The original has no entries for 1730-10-03 to 10-30.

Corrections are welcome as issues or pull requests.

## Licence

- Translations, data and glossary: [CC BY 4.0](LICENSE)
- Code in `pipeline/`: [MIT](pipeline/LICENSE)
- Source: Nationaal Archief 1.04.21, stated as fully public with no copyright restrictions. Scans are linked, not redistributed.

## Citation

Please cite this dataset and the source. Dataset: pettinesssss (2026). *Dagregisters of the Dutch Factory in Japan (1633–1860): AI-assisted draft translations into Traditional Chinese and Japanese*. Zenodo. https://doi.org/10.5281/zenodo.24990092 (all versions; v1.0.0 is 10.5281/zenodo.24990093)

Source:

> Nationaal Archief, Den Haag, Nederlandse Factorij in Japan, nummer toegang 1.04.21, inventarisnummer …
