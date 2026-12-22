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
- [P] `deaths_n`, `injured_n` and `affected_n` sum explicit numeric counts
  by label, including forms with kişi, işçi or çalışan. An absent category is
  null. An explicit zero stays zero. Affected counts remain separate from
  injuries. Totals sum known counts without inferring unreported counts.
- [P] `casualty_parse_status` is `parsed` when recognized expressions account
  for the cell apart from separators, `partial` when some text remains after
  matching at least one count, and `unparsed` when no count matches, including
  blank or dash placeholders. Partial matches keep all recognized counts.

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

## Locked, exposure-blinded temporal validation

[P] Synthetic tests cover the separate `--seal-2025 AGE_RECIPIENT` path,
the tag gate, failure handling and repeat-run rejection using mocked
encryption. [U] Actual encryption and the revised 2025 totals are pending.
[R] Use only after author approval and an exact tag on the reviewed commit.
Use the author's verified public age recipient and keep the private key
outside the repository. Never send the private key in chat.

[R] Follow the [sealing instructions](../data/sealed/README.md). The planned
run compares retained raw cells with the original JSONL in memory, emits
aggregate differences only, and compares death and injury totals with
20 and 173. It serializes the revised rows as UTF-8 CSV in memory with
CRLF record separators, JSON-encoded review lists and blank null counts.
It encrypts the CSV to `kmo_2025.enc`, writes the plaintext CSV digest to
`kmo_2025.sha256` and removes the original JSONL only after verifying the
writes and its original hash. No new plaintext file is required.
Only the digest is eligible for Git after approval. No decryption or
exposure linkage is authorized.

[R] Record every run in [the log](analysis_log.md) and append new observations
to [the disclosure](DISCLOSURE.md).
