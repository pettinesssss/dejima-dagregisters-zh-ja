# entries.jsonl.gz

One JSON object per line, one line per entry (61,855). 每行一條。1 行 1 条。

| field | meaning |
| :--- | :--- |
| `entry_id` | entry id (`inv068_s0012_03` style) |
| `inv_nr` | inventory number in Nationaal Archief 1.04.21 |
| `type` | `day` (diary day), `list` (cargo/price list), `title` (volume front matter) |
| `scan_start`, `scan_end` | scan numbers |
| `image_url` | link to the first scan on nationaalarchief.nl |
| `normalized_date` | Gregorian date, ISO format |
| `date_confidence` | how the date was determined |
| `raw_htr` | machine transcription as produced by Loghi (not corrected) |
| `margin_lines` | marginal notes from the HTR |
| `corrected_dutch` | Dutch text after AI correction |
| `corrections` | list of changes made to the HTR text |
| `illegible` | passages marked illegible |
| `zh_hant_translation` | Traditional Chinese translation |
| `jp_translation` | Japanese translation |
| `status` | `qa_passed` or `needs_review` |
| `qa_flags` | reasons an entry needs review |
| `translation_model` | model that produced the translation (null for 13 entries where the run log is missing) |
