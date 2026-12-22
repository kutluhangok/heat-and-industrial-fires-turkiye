# Ek-1 extraction checks

[P] The initial run on 2026-12-20 yielded **3,206 table rows on 102 PDF pages**.
These are transcription checks for the full appendices, including both reported
event types. No seasonal, geographic or outcome filter was applied.

| KMO annual report | PDF pages, inclusive | Pages | Initial grid rows | Expected [P] | Saved [P] | Saved − expected | Initial method [P] |
|---|---|---:|---:|---:|---:|---:|---|
| 2018 | 13–18 | 6 | 436 | 436 | 436 | 0 | Standard |
| 2019 | 19–31 | 13 | 541 | 541 | 541 | 0 | Standard |
| 2020 | 20–38 | 19 | 494 | 493 | 493 | 0 | Standard except p. 30 |
| 2021 | 21–39 | 19 | 395 | 394 | 394 | 0 | Standard except p. 31 |
| 2022 | 22–44 | 23 | 587 | 587 | 587 | 0 | Standard |
| 2025 | 15–36 | 22 | 755 | 755 | 755 | 0 | Standard |

[P] The primary sources are the Ek-1 tables on the pages above, identified by
[local PDF hashes](analysis_log.md#2026-12-20--ek-1-extraction). [P] Report
text confirms the expected totals on PDF pages 4 and 6 (2018), 3 and 6
(2019), 4 and 7 (2020 and 2021), and 4 and 7 (2022).
[P] The original 2025 run counted 755 appendix rows. [V] The earlier
[headline check in protocol §G.2](protocol.md#g2-what-has-been-seen-what-remains-unseen)
records the same total from the [KMO report](https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf).
[U] The author also reports 755 in the Excel table. Neither the workbook
nor the page number for the 2025 narrative total was checked in Stage B.

## Why two initial counts differed

[P] Standard extraction uses PyMuPDF 1.27.2.3 `find_tables` on the page drawings.
An identical horizontal stroke from (36.00, 559.36) to (383.53, 559.36) PDF points
crosses the last record on two pages. The initial extractor excluded just that stroke
on those pages before reading cells. It preserved the lower borders and tagged
each affected page with a separate extraction method.

- [P] **2020, p. 30.** The stroke created a 29th band containing the second
  lines of two cells from the preceding record, with no date or event label.
  Reading the corrected grid preserved both lines in each cell. The event
  column contained 28 words and the corrected grid contained 28 records.
- [P] **2021, p. 31.** The stroke created a 23rd band with empty interior
  cells and spanning outer cells. There were 22 event words and 22 records
  after removing the stroke from the drawing input.
- [P] **2018, 2019, 2022 and 2025.** The initial and saved counts agreed.
  The 2025 blank vertical gutter affected column handling only.

[P] Every page passed the header check and a separate count of words inside
the event-type column using text positions. Each saved row had a unique
year, PDF page and row index. The extractor checked the JSONL round-trip.
The initial version compared expected totals after writing. No truncation, padding or
deduplication was used.

## Revision on 2026-12-21 • 2018–2022 only

[P] The revised run saved **2,451 rows across 80 pages**. All five row
counts remained unchanged. The footer stroke occurs exactly once on each of
the 51 pages from 2019 through 2021. Removing it across that layout preserved
all previously retained source strings. The new batch checks all counts
before replacing any file.

### Annual casualty reconciliation

[P] The 2018–2022 references are one-based KMO report pages. The 2025 row
uses the [published report](https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf)
and the [Stage C seal](analysis_log.md#stage-c-seal--2026-12-22).
Differences are table minus text. The narrative and appendix are preserved separately.

| Year | Text pages | Text deaths | Table deaths | Difference | Text injured | Table injured | Difference |
|---|---|---:|---:|---:|---:|---:|---:|
| 2018 | 4, 6, 10 | 25 | 25 | 0 | 72 | 76 | +4 |
| 2019 | 3, 6, 16 | 30 | 30 | 0 | 134 | 134 | 0 |
| 2020 | 4, 7, 17 | 29 | 29 | 0 | 239 | 239 | 0 |
| 2021 | 4, 7, 18 | 8 | 18 | +10 | 103 | 114 | +11 |
| 2022 | 4 | 22 | 22 | 0 | 139 | 139 | 0 |
| 2025 | published report | 20 | 20 | 0 | 173 | 180 | +7 |

[U] The 2025 difference is unresolved. See [DISCLOSURE, 2026-12-22](DISCLOSURE.md#2026-12-22--stage-c-seal-of-the-2025-extraction).

- [P] In 2018–2022 all 251 non-placeholder casualty cells parsed completely. The
  remaining 2,200 cells were empty or dashes and carry unparsed status.
  The revised grammar includes the four injuries at 2020 PDF p. 32,
  row 10. No value was adjusted to match a narrative total.
- [P] **Source anomaly.** On 2020 PDF p. 32, rows 24 and 25 match across
  every raw field. Both retain their own provenance. [U] Whether they
  describe a single incident is unresolved.
- [U] The reasons for the 2018 and 2021 differences remain unknown.

### Private cell comparison, aggregate summary

[P] The revised files contain **28,051 source cells**. The comparison
restored 824 previously suppressed raw strings and changed **zero** previously
retained raw strings. The normalized and ASCII change columns below exclude
the newly restored strings. ASCII changes include dash placeholders.

| Year | Restored company | Restored other | Restored casualty | Changed normalized | Changed ASCII | Province token before → after |
|---|---:|---:|---:|---:|---:|---|
| 2018 | 101 | 0 | 0 | 4 | 984 | 435 → 435 / 436 |
| 2019 | 123 | 0 | 0 | 61 | 2,479 | 541 → 541 / 541 |
| 2020 | 96 | 0 | 1 | 371 | 2,879 | 467 → 493 / 493 |
| 2021 | 140 | 68 | 0 | 646 | 2,862 | 377 → 394 / 394 |
| 2022 | 216 | 79 | 0 | 1 | 3,251 | 586 → 586 / 587 |

[P] The token check searched the ASCII version of the combined province
and district field for any whole alphabetic token in a working list of
81 province names. It assigned no location. [U] A token match does not
establish geographic accuracy. One row each in 2018 and 2022 lacked a match.

[P] The private comparison contains 39,447 field changes including derived
columns and metadata. Reversing them in memory reproduced each of the five
original file digests. No validation-year row was included.

## Stage B in-memory checks • 2026-12-22

[P] All 28,051 raw UTF-8 cells matched O2 byte for byte. The only derived
field to change was `casualty_parse_status`. In 2,200 rows it changed
from unparsed to placeholder. All other fields had zero changes.
No local JSONL was replaced. The annual death and injury counts and
differences in the reconciliation table above are unchanged.

| Year | Raw cells | Parsed | Placeholder | Partial | Unparsed | Status changes |
|---|---:|---:|---:|---:|---:|---:|
| 2018 | 3,924 | 48 | 388 | 0 | 0 | 388 |
| 2019 | 5,951 | 58 | 483 | 0 | 0 | 483 |
| 2020 | 5,423 | 60 | 433 | 0 | 0 | 433 |
| 2021 | 5,122 | 47 | 347 | 0 | 0 | 347 |
| 2022 | 7,631 | 38 | 549 | 0 | 0 | 549 |

[P] The pinned pdfplumber check matched 28,048 cells exactly. In three
2022 combined location cells it returned one additional internal ASCII
space. All non-whitespace characters agreed. The check reports these
differences separately and leaves both readings untouched. [U] The
earlier reviewer's report of full agreement may reflect different
comparison settings. Its exact comparison procedure was unavailable.

## What remains unverified

- [U] Cell accuracy against printed originals. The reviewer's independent
  pdfplumber comparison used the same underlying PDFs. No manual double
  entry was performed here.
- [U] Whether each line-end hyphen was a word break, the equivalence of
  differently named columns, actual occurrence dates, reporting channels,
  duplicate status, location accuracy and completeness of reporting.
- [U] The five partial and three unparsed 2025 casualty cells await
  [author adjudication](codebook.md#casualty-adjudication-rules-for-2025-fixed-before-any-cell-is-viewed-r).
