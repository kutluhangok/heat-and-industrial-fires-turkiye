# Ek-1 extraction codebook

[P] One UTF-8 JSON object per report row goes to `data/processed/ek1_YYYY.jsonl`.
All source and output files stay local. The [extraction summary](extraction_summary.md)
gives the source page ranges and the [run log](analysis_log.md) identifies
each KMO annual PDF and output by SHA-256.

## Source columns

[P] Column numbers are one-based, in printed order. Headings below collapse
line breaks. The [schema checks](../src/extract/layout.py) ignore whitespace
in headings only. A field absent from a year's schema has no keys in its file.

| Printed heading | Output stem | 2018 | 2019 | 2020 | 2021 | 2022 | 2025 |
|---|---|---:|---:|---:|---:|---:|---:|
| Tarih | `date` | 1 | 1 | 1 | 1 | 1 | 1 |
| Olay Türü | `event_type` | 2 | 2 | 2 | 2 | 2 | 2 |
| Ölü/Yaralı Sayısı (2018), Kayıp (later) | `casualties` | 3 | 3 | 3 | 3 | 3 | 3 |
| Firma İsmi | `company` | 4 | 4 | 4 | 4 | 4 | 4 |
| Tutuşturma Kaynağı | `ignition_source` | 5 | 5 | 5 | 5 | 5 | 5 |
| Oluş Biçimleri | `mechanism` | — | 6 | 6 | 6 | 6 | 6 |
| İl/İlçe | `province_district` | 6 | 7 | 7 | 7 | 7 | — |
| Yer | `place` | — | — | — | 8 | 8 | — |
| İl | `province` | — | — | — | — | — | 7 |
| Blank gutter | omitted | — | — | — | — | — | 8 |
| İlçe | `district` | — | — | — | — | — | 9 |
| Mahalle / OSB | `neighborhood_osb` | — | — | — | — | — | 10 |
| Fabrika Türü (2018–2020), Tesis Türü (later) | `facility_type` | 7 | 8 | 8 | 9 | 9 | 11 |
| Sektör | `sector` | 8 | 9 | 9 | 10 | 10 | 12 |
| Bölüm/Ekipman | `section_equipment` | 9 | — | — | — | — | — |
| Bölüm (Bölümz in 2025) | `section` | — | 10 | 10 | 11 | 11 | 13 |
| Ekipman/Malzeme (Ekipman Malzeme in 2022) | `equipment_material` | — | 11 | 11 | 12 | 12 | — |
| Ekipman | `equipment` | — | — | — | — | — | 14 |
| Diğer | `other` | — | — | — | 13 | 13 | — |

## Representation and privacy • 2026-12-21

- [P] Under the revised local policy, `*_raw` preserves each string from
  PyMuPDF, including company, Diğer, casualties, placeholders, punctuation
  and line breaks. The extractor no longer suppresses entire cells or
  produces a suppression list. Local files may contain personal information.
  No identity fields are derived. [R] Never publish names, commit rows or
  share the private comparison file.
- [P] `*_norm` applies NFC, maps `I → ı` and `İ → i` before lowercasing,
  rejoins letter sequences split by a hyphen and a line break, and collapses
  whitespace. `hyphen_review_fields` lists each affected stem once.
  [U] A joined hyphen may be genuine. The flag identifies candidates for
  manual review. Within-line hyphens stay in the normalized string.
- [P] `*_ascii` maps dotless ı to i, applies NFKD, replaces dash punctuation
  and the minus sign with spaces, removes remaining non-ASCII characters and
  collapses whitespace. This lossy search key can turn a lone dash into an
  empty string. Consult the raw cell to distinguish placeholders.
- [P] Each record carries `report_year`, `source_sha256`, `page`, `row_index`,
  `pymupdf_version` and `extraction_method`. PDF pages and within-page
  body rows start at 1. The repeated header is excluded.
  `pymupdf.find_tables.exclude_crossing_rule` indicates removal of the
  shared footer stroke on all 2019–2021 pages. Other layouts use
  `pymupdf.find_tables`.

## Derived fields

- [P] `date_precision` is `day` for a valid numeric day/month/year, `month`
  for a month and year alone, or `unknown` otherwise. Separators may be dots,
  slashes or hyphens. `date_iso` is YYYY-MM-DD, YYYY-MM or null. Validation
  blocks replacement if a year is missing or differs from the report year.
  `date_basis` is always `unknown` pending source-channel evidence. The
  extraction never shifts dates or fills in days.
- [P] `event_type` maps normalized yangın to `fire` and patlama to
  `explosion`. Unknown labels block the batch.
- [P] `deaths_n`, `injured_n` and `affected_n` sum explicit counts by label,
  including digits, Turkish number words bir through on, label-first forms
  with a colon, severity modifiers and intervening nouns such as itfaiye eri.
  Parenthetical details are excluded to avoid counting a subset twice.
  An absent category is
  null. An explicit zero stays zero. Affected counts remain separate from
  injuries. Totals sum known counts without inferring unreported counts.
- [P] The parser rejects an immediate Turkish negation suffix (`ma` or
  `me`) after yaralı, yaralan, kaybet or yitir. It excludes ölümden and
  ölümcül from death labels. Ölümcül can modify an explicit injury label.
  [R] The author manually adjudicates any 2025 partial or unparsed cell
  and logs the decision in [DISCLOSURE](DISCLOSURE.md) without cell text.
- [P] `casualty_parse_status` is `parsed` when recognized expressions account
  for the cell apart from separators, `partial` when some text remains after
  matching at least one count or parentheses were set aside, and `unparsed`
  when no count matches. Empty strings, a single hyphen, en dash, em dash
  or question mark receive `placeholder`.
- [R] For the ≥1 casualty indicator use 1 if any count is positive and
  0 otherwise. Exclude placeholder rows in a sensitivity analysis.
  [U] The meaning of a dash in the KMO tables remains uncertain.

## Local reproduction

[R] Use Python 3.10 and `data/raw/kmoYYYY.pdf` for 2018–2022. Check the working
tree and recent history first. From the repository root run

```sh
python -m pip install -r src/extract/requirements.txt
python -m unittest discover -s tests -v
python -m src.extract
```

[P] The default command checks all five reports before replacing any output.
It verifies headers, cell structure, event word counts, page coverage, row
indices, dates, event types, annual row counts and staged JSONL round-trips.
Annual casualty differences are reported without altering counts. Final
renames are atomic per file. The batch has no rollback for an operating
system failure between renames.

[P] The one-time `--diff` option also compares existing local files by
source hash and row reference. It rejects changes to previously retained raw
cells. `ek1_diff_2018_2022.jsonl` stores year, page, row index, field, change
type and before/after values. It is private and protected against overwrite.
A normal rerun leaves it alone.

[R] For read-only QA install `src/extract/requirements-qa.txt` and run
`python -B -m src.extract.qa` with the development JSONL baseline present.
The command compares PyMuPDF with that baseline and with pinned pdfplumber.
It reports whitespace-only discrepancies separately and stops on other cell
differences. PyMuPDF remains the extractor.

## Locked, exposure-blinded temporal validation

[P] Canonical CSV v1 requires Python 3.10, Unicode database 13.0.0,
PyMuPDF 1.27.2.3 and MuPDF 1.27.2. Verification compares these values
with the manifest. Python patch version, OS name, OS release and machine
architecture are recorded for diagnosis. They do not gate verification.

[R] Treat native MuPDF warnings as structural diagnostics. Native writes
to file descriptor 2 bypass Python's redirect_stderr. These warnings
describe PDF structure and omit cell text. Do not copy raw diagnostics
into public logs.

[R] Follow the [author procedure](../data/sealed/README.md). The separate
`--seal-2025` option accepts no keys on the command line. After author
approval it uses the two committed public recipients. Only the CSV digest
and the manifest are eligible for commit after the seal. The ignored
ciphertext remains local. No decryption or exposure linkage is authorized.

[R] Canonical CSV v1 uses the exact field order recorded in the manifest,
UTF-8 without a BOM, comma separators, minimal double quoting with doubled
internal quotes and CRLF record endings. Preserve embedded newlines. Lists
use Python JSON serialization with default separators and ASCII escapes.
Blank typed counts represent null. Empty text remains empty text. Include
a header and the final CRLF. Compute SHA-256 over these plaintext bytes
in memory. Record every run in [the log](analysis_log.md) and append new
observations to [the disclosure](DISCLOSURE.md).

### Known limitations of the frozen casualty grammar (ek1-v1.0)
- [P] The negation lookahead covers yaral…, kaybet and yitir but not the öl(ü|dü|üm)
  stem. "1 işçi öldürülmedi" yields deaths 1 with status parsed.
- [P] Remaining false positives carry status partial ("2 kişi ölümle burun buruna" →
  deaths 2). False negatives are unparsed ("1 işçi ölmüş", "ölümcül: 1").
  Sub-counts in parentheses are excluded and flagged partial.
- [R] Frozen fields are never edited. Corrections live in a separate adjudication overlay.

### Durability of the seal
- [P] seal.py calls os.fsync on the three artifacts and on data/sealed before removing
  the legacy plaintext. [U] On macOS, fsync does not force the drive cache to stable
  storage; F_FULLFSYNC does. Recovery after power loss relies on rebuilding from
  kmo2025.pdf and the tag (data/sealed/README.md).

### Casualty adjudication rules for 2025 (fixed before any cell is viewed) [R]
- Scope: cells whose frozen status is partial or unparsed (5 and 3 in 2025).
- Count only explicit numbers tied to a death, injury or affected label. Number words count.
- When a cell gives a total and a breakdown, use the total. Sub-counts are not added.
- A negated statement gives 0 for that category. An unclear cell stays null with reason
  "ambiguous".
- Reason codes: grammar-miss, sub-count, negation, number-word, ambiguous, other.
- The author alone reads only the casualty cell at each listed page and row. No assistant
  sees cell text.
- Decisions are stored locally in the gitignored
  data/processed/casualty_adjudication_2025.csv, with columns report_year, page,
  row_index, source_sha256, deaths_adj, injured_adj, affected_adj, reason. No cell text.
  Commit only its SHA-256.
- The primary outcome does not use casualties. Secondary casualty outcomes use frozen
  fields plus the overlay; a sensitivity analysis uses frozen fields only.
- Any listing tool lives outside src/ so that --verify-2025 keeps matching.
- Scope extension, fixed before any cell is viewed: also flag parsed cells in which a
  death, injury or affected label matched a word form outside this list:
  ölü, öldü, ölüm, yaralı, yaralandı, yaralanan, yaralanmış, etkilenen, etkilendi,
  etkilenmiş, "hayatını kaybetti", "yaşamını yitirdi".
  The listing tool reports the number of such cells first. The author decides whether to
  read them. The same rules apply to them.
