# Disclosure log: what has been seen before analysis lock

Keep this file dated and append-only. It goes into the OSF registration and the paper.

## As of 2026-11-08
- 2017–2024: simple weather–incident correlations were explored in the DSA 210 project. Province-centre weather was taken from NASA POWER. Result: "statistically detectable but substantively tiny". The ML severity classification was also explored (moderate macro-F1).
- 2025: the KMO report (published June 2026) was read. Seen from it:
  - headline totals: 755 incidents (700 fires, 55 explosions), 20 deaths, 173 injuries;
  - the contributor list (Adana, Ankara, Afyonkarahisar, Bursa, Eskişehir, İstanbul, İzmir, Muğla fire departments; Doğa Sigorta; İSİG);
  - a qualitative note of a May–July increase.
- The research question and the case-crossover design were chosen after the 2025 report was public.
- **Not yet done:** joining 2025 incidents to 2025 weather.

## As of 2026-12-18
- All nine KMO reports (2017–2025) and the 2024 draft Excel were inspected by script for aggregate properties only: headline totals, contributor lists, Ek-1 row counts, column schemas and which pages are image-only. For 2025 this included the Ek-1 row count and the share of rows with a known ignition source (219 of 755).
- The 2025 incident dates and locations were **not** joined to any weather data, and no 2025 weather series has been retrieved.
- The 2024 draft Excel has a per-record source column, which was tabulated (counts by source, and ignition-source completeness by channel). This was done on 2024 data, which belongs to the exploration period, not the 2025 validation period.
- The synthetic simulations were re-summarised and the model-equivalence check was re-run on a regenerated synthetic dataset (see `analysis_log.md`). No real-data estimate has been produced.

## OSF registration
- Date: _pending_
- Link: _pending_
- Code release tag / Zenodo DOI: _pending_

## 2026-12-20 • Ek-1 extraction and count checks

- [P] The engineering pass read the six local KMO reports for 2018–2022 and
  2025. For 2018–2022 it checked header layouts, date formats and validity,
  event labels, casualty-count formats, cell structure and provenance.
  Two extra grid bands were investigated using layout and word positions
  ([notes](extraction_summary.md)). The other report years were not processed.
- [P] For the **2025 locked, exposure-blinded temporal validation**, the
  script searched for appendix markers and counted drawings to locate the
  table. Visible diagnostics included PDF length, page dimensions, rotation,
  table boxes, row and column counts, column widths, headings and text-search
  hit counts for header and event words on sample pages 15, 16 and 36.
  The page 15 header alone was rendered. The blank gutter was checked on
  those three pages and validated during extraction on every page.
- [P] Software read the cells on PDF pages 15–36, applied the
  [field and privacy rules](codebook.md), normalized retained strings,
  assigned date and event flags, counted event-column words against grid
  rows, and saved **755 rows** locally. File checks covered row counts,
  serialization, source and output hashes, page coverage, indices and method.
  No 2025 incident rows, dates, locations, names or narratives were displayed
  to the assistant. No date, location, channel or exposure distributions
  were calculated for 2025.
- [P] No geocoding, weather access, exposure linkage or modeling took place.
  The sealed directory was not opened. The [run log](analysis_log.md)
  records the probes, extraction and checks.

## 2026-12-21 • Local retention decision and 2025 deviation

- [P] The 2026-12-20 run used untagged working-tree code and wrote a
  plaintext 2025 JSONL in the ignored processed directory. This deviated
  from the [tagged extraction and sealing procedure](../data/sealed/README.md).
  The run suppressed non-placeholder company and open-note fields and
  casualty cells outside its original count grammar. The historical codebook
  link above now describes the revised policy.
- [U] The reviewer reported a read-only check on 2026-12-20, including
  in-memory re-extraction and byte comparison, pdfplumber comparison and
  scratch-copy mutation tests. For 2025 the visible diagnostics were
  aggregate counts of cell mismatches, event types, suppressed fields,
  casualties, whitelisted words in suppressed casualty cells and line-break
  hyphens. The reviewer reported no display of individual 2025 records,
  dates, locations or names. See the [review log](analysis_log.md).
- [P] Following the author's decision of 2026-12-21, the local extractor
  preserves company, Diğer and casualty text verbatim, with separate
  normalized and ASCII versions. It parses labeled counts only. The five
  2018–2022 files and the private field comparison were written under
  `data/processed/`. The comparison included the two specified 2020
  source checks, casualty totals and aggregate province-token coverage.
  Public documentation contains no names from these records.
- [P] The revised default run omitted 2025. Only the tracked instructions
  were read via Git. No real validation extract was read, replaced, sealed
  or deleted in this pass. The earlier plaintext remains pending a tagged
  commit and encryption. Tests used synthetic inputs and mocked encryption.
  No exposure data, geocoding, linkage or models were used. The 2025 arm
  remains a locked, exposure-blinded temporal validation.

## 2026-12-22 • Scope of the planned commitment

[R] Treat sealing as a commitment to a reproducible extraction, not a
guarantee of secrecy. The source PDF remains in `data/raw/`. Removing
a directory entry does not guarantee secure erasure of the plaintext or
its backups. Stage B covers implementation and documentation only. The
author must separately approve Stage C after review.

## 2026-12-22 • Information available before the grammar revision

- [U] The reviewer's 2026-12-20 aggregate diagnostics also included
  company-word overlap counts by column, characters outside the table and
  pdfplumber table and row counts. The reported 2025 whitelist word
  frequencies informed the revised casualty grammar before tagging.
  The aggregate vocabulary was therefore available during development.
- [U] The working-tree review and the review of commits `f183eaf` and
  `49d2f5a` on 2026-12-22 used real data only from 2018–2022. The
  reviewer reported no 2025 file access in either review.
- [P] Stage B compared development-year extraction with the saved O2
  files in memory. The 2025 PDF and legacy extract were not opened.
  No weather data, linkage or geocoding were used.

## 2026-12-22 • Third review, revisions and key setup before Stage C

- [U] The independent review of `49d2f5a..08fba50` was read-only. It used
  real data only from 2018–2022, compared the 2022 cells exactly with
  pdfplumber, tested synthetic casualty phrases and ran 17 mutations
  in a disposable copy. Six survived. The reviewer reported no installation
  and no access to 2025 files. The verdict was REVISE BEFORE STAGE C.
- [P] The reviewer clarified that the 2026-12-20 comparison of 37,866
  cells ignored whitespace. The exact 2022 check gave 7,628 matches,
  three additional internal spaces in pdfplumber location cells and
  zero other differences, consistent with the logged checks here.
- [P] The C1 grammar changes for negation and non-death labels used only
  synthetic phrases and 2018–2022 data. The 2025 aggregate word frequencies
  that informed the earlier grammar remain disclosed above. No additional
  2025 input was used. All O2 files were preserved.
- [P] The [revision runs](analysis_log.md) covered in-memory QA, 43
  synthetic tests and 96 mutations, including 66 in the sealing module.
  All tests passed and no mutation survived. Temporary repositories and
  synthetic fixtures were used for tag and seal tests. No project tag,
  actual seal, real validation verification or exposure linkage took place.

### Key custody record • 2026-12-22

[U] The setup assistant reported downloading `age-v1.4.0-darwin-arm64.tar.gz`
from the [official age v1.4.0 release](https://github.com/FiloSottile/age/releases/tag/v1.4.0)
and matching the archive digest published by GitHub. [P] The local tools
in `~/.local/bin/` both reported v1.4.0 and matched the supplied binary hashes.

| Artifact | SHA-256 |
|---|---|
| Archive [U] | `4df1e454ac5385da12332df159e74c1c834cd59aac80dc084d0dcac3a9ce4876` |
| age [P] | `07af3c9eb6db71ff3a59ab89a08fa7af08bd80bbf4d8295b1c5fe0a61de2dc81` |
| age-keygen [P] | `950cb06b5860ead929d6723d71e9aa126ff6a70f49ed3c7084a1e416dd78f152` |

[U] According to the setup record, the first two default post-quantum
keys were deleted unused. The extractor accepts classic X25519 recipients,
so two independent identities were generated with `age-keygen -pq=false`.
The private identities reside under `~/.kmo-age/` on internal storage
(directory mode 700, files 600). The setup assistant reported that
age v1.4.0 emits a quantum warning on stderr for classic recipients.
The synthetic custody proof encrypted to both recipients and verified
each identity separately at 22:15 +0300 on 2026-12-22. The recorded
outcome was **both keys verified**. No 2025 data were used.
Private identities and the archive were not inspected in this revision.

The author removed the author-only custody restriction on 2026-12-22.
Assistants may install age, generate keys and run the synthetic custody
check. Secret lines must never be printed, logged or committed.
No key material is included here.

## 2026-12-22 • Stage C seal of the 2025 extraction
- [P] Annotated tag `ek1-v1.0` (tag object f1e409e25d735c3c8cc704fd332f6a8cddc8ad19,
  created 22:57:16 +0300) marks commit 61c648ecb18b1e3619f55b8c0eb2da927038c2e1.
  The one-time seal ran at 2026-12-22 22:57:39 +0300 on Python 3.10.14, Unicode 13.0.0,
  PyMuPDF 1.27.2.3, MuPDF 1.27.2 and age v1.4.0. It encrypted the canonical CSV v1
  to the two committed recipients and removed the legacy plaintext JSONL.
- [P] Canonical CSV SHA-256: a87661c887de86dfe069438cf7a1539fea4e901d06e154c69bf4e9356101067f
  (755 rows, 54 fields). A pre-commit `--verify-2025` printed MATCH.
- [P] Aggregates displayed during the seal, and nothing else:
  - 398 restored raw cells (363 company, 35 casualty) and 0 changed retained cells;
  - casualty statuses 94 parsed, 5 partial, 3 unparsed, 653 placeholder;
  - totals 20 deaths and 180 injuries, against 20 and 173 in the report text.
  No 2025 rows, dates, locations, names or cell text were displayed to any assistant.
- [U] The +7 injury difference is unresolved and is not treated as an extraction error.
  The table also differs from the narrative in 2018 (+4 injuries) and 2021 (+10 deaths,
  +11 injuries). Under the original count-only grammar, the reviewer's 2026-12-20
  diagnostic summed 169 injuries; the extended grammar raised the sum. Possible
  contributors:
  - narrative totals compiled differently from Ek-1;
  - repeated counts within a cell;
  - residual grammar false positives (see the codebook).
  No value was adjusted.
- [P] No decryption, weather access, exposure linkage, geocoding or modelling took place.
  The 2025 arm remains a locked, exposure-blinded temporal validation.
- [P] A fifth independent review (2026-12-22) read only the manifest, the digest, Git
  metadata, file modes and source code. It opened no 2025 input or private identity.

## 2026-12-23 • Correction to the Stage C entry
- [P] The seal displayed only the total of 398 restored cells. The split 363 company /
  35 casualty comes from the reviewer's 2026-12-20 in-memory count of withheld fields in
  the legacy 2025 run (analysis_log, 2026-12-20 review rows). The 2025 schema has no Diğer
  column, so these were the only withheld fields, and 363 + 35 = 398.
- [P] The repository was renamed to heat-and-industrial-fires-turkiye on 2026-12-22.
  `main` and tag ek1-v1.0 were pushed before the rename (main b5f7b4d); the old URL redirects.

## 2026-12-23 • Stage E1–E2: casualty adjudication listing
- [P] tools/casualty_review.py (commit 2f6e970) re-extracted 2025 in memory from the
  tagged source. Before producing any output it checked:
  - a clean main and an empty src/ diff against ek1-v1.0;
  - tag/manifest consistency, the pinned runtime and the PDF hash;
  - the sealed CSV digest a87661c8… after re-extraction.
  It prints only aggregates or page/row/status references, never cell text.
- [P] `--count` (run once, exit 0) displayed:
  - statuses 94 parsed, 5 partial, 3 unparsed, 653 placeholder (equal to the seal);
  - 8 partial+unparsed cells;
  - 0 parsed cells flagged by the 2026-12-23 word-form rule.
- [P] With no flagged parsed cell, adjudication covers the 8 partial or unparsed cells.
  [U] The +7 injury difference does not come from unlisted or negated label forms in
  parsed cells. It remains unresolved.
- [P] `--list` showed the page, row and status of the 8 cells to the assistant.
  `--template` wrote the local, gitignored overlay template (mode 600, references only,
  SHA-256 678e20b3550bfb96d3cd6ce9f34d860df32b30f4c988babedbcb55169ff54143). No cell text was displayed.
- [P] A seventh independent review (2026-12-23) was read-only: code, tests and synthetic
  mutations; no 2025 input was opened. Verdict PASS. Four untested guards are backed up
  by other checks.
