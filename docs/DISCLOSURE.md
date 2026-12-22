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
