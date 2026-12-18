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
