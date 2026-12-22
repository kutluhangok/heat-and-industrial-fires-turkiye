# Weather and reported industrial fires in Türkiye — design and simulation

**Status: study design and synthetic simulation only. No real-data results are reported here.**

This repository documents a planned observational study of whether short-term hot weather is associated
with *reported* industrial fires in Türkiye. The incident data come from the annual
*Endüstriyel Yangınlar ve Patlamalar* reports of the TMMOB Chamber of Chemical Engineers, Istanbul Branch
(KMO), 2017–2025. The repository contains the study protocol, the simulation code used to
check the statistical design, and the disclosure log. It does **not** contain any incident-level data.

## What is here

| Path | Content |
|---|---|
| `docs/protocol.md` | Study protocol (draft). Not a registered pre-analysis plan until a registration link appears in `docs/DISCLOSURE.md` |
| `docs/DISCLOSURE.md` | Append-only log of what the author had seen before the analysis was locked |
| `docs/analysis_log.md` | Log of every code run (date, script, purpose, exploratory or confirmatory) |
| `src/` | Local Ek-1 extraction, normalization and validation |
| `tests/` | Synthetic extraction tests, including an in-memory PDF fixture |
| `prototype/` | Synthetic-data simulation and model-equivalence checks (Python, plus one R script) |
| `prototype/results/` | Stored Monte Carlo output and the summary tables quoted in the protocol |

## Design in one paragraph

Outcome: KMO-recorded industrial **fires** in May–September, dated to the day and located to district or better.
Exposure: lag 0–1 mean of the daily maximum 2 m temperature (ERA5-Land) as an **anomaly** from the location's
day-of-year climatology, per +5 °C. Model: conditional Poisson (equivalent to a time-stratified case-crossover),
strata = location × year × month × weekday, holiday indicators only, standard errors clustered by year-month,
with a year-month block bootstrap. The estimand is an association with **reported** fires: it mixes any effect
on fire occurrence with any effect on whether a fire enters the registry (protocol §C).

## What the simulation shows

All numbers below come from synthetic data and say how the *method* behaves, not how the real registry behaves.

- Conditional Poisson, conditional logit and `pyfixest.fepois` give the same coefficient (checked in
  Python, and independently with a package-free conditional likelihood; the R side is in `prototype/equiv.R`).
- `pyfixest`'s default iid standard error counts conditioned-out strata as parameters and is about 14 % too large
  here; `ssc=pf.ssc(k_fixef="none")` gives the correct model-based SE.
- With absolute temperature and month strata, a seasonal baseline biased the null estimate to RR ≈ 1.03
  (13 % false rejections). Using the anomaly from the local day-of-year climatology removed the bias.
- With about 1,850 warm-season fires, the 80 %-power minimum detectable effect in the synthetic world is
  roughly RR 1.16 per +5 °C. The real study is therefore expected to be an **estimation study**, not a test of a
  small effect.

## Limitations stated up front

- This is a registry of reported incidents compiled from press scanning and requests to some fire departments,
  not a census. The contributing departments change from year to year.
- Weather-dependent reporting cannot be separated from weather-dependent occurrence without per-record source
  information, which is not available to the author.
- The author had looked at simple weather–incident correlations for 2017–2024 before this protocol was written
  (see `docs/DISCLOSURE.md`), so the analysis is not fully confirmatory. Data for 2025 are treated as a
  locked, exposure-blinded temporal validation, not a replication.
- No claim is made about trends, between-province risk, or that heat *causes* fires.

## Data

The KMO reports are not redistributed here: they carry no reuse statement and no written permission to
redistribute them or derived incident-level data has been obtained.

For the README and extraction documentation, **[P]** means verified by running
project code or a logged check, including `src/`, `tests/` and `prototype/`.
The protocol's narrower definition remains local to that draft.

[P] The [local Ek-1 extractor](src/extract/) processes 2018–2022 by default.
The 2025 validation requires a separate, explicitly requested run on a tagged commit.
Source PDFs, local rows and cell differences stay in the git-ignored
`data/raw/` and `data/processed/` directories. These files can contain names.
See the [codebook and run instructions](docs/codebook.md) and
[aggregate extraction checks](docs/extraction_summary.md).

## Reproduce the simulation checks

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd prototype
python make_one_dataset.py one_dataset.csv
python check_equivalence.py one_dataset.csv     # expect b = 0.169132 in every row
python summarize.py results/sims.jsonl results/sims2.jsonl results/sims3.jsonl
# optional, needs R with gnm, survival, sandwich:
Rscript equiv.R
```

The Monte Carlo itself (`sim_run.py`, 500 replicates per scenario, two worker processes) takes much longer;
its stored output is in `prototype/results/`.

## AI assistance

The protocol, code and text were drafted with the help of an AI assistant (Claude, Anthropic) and revised after
an adversarial review by a second AI system. The author is responsible for the content.

## Licence and citation

Code: MIT (`LICENSE`). Documents and results tables: CC BY 4.0 (`LICENSE-docs.md`).
[V] The extractor dependency [PyMuPDF](https://github.com/pymupdf/PyMuPDF#licensing)
has separate AGPLv3 and commercial licensing options.
[P] An independent reviewer's whitespace-insensitive pdfplumber comparison found no differences on 37,866 cells (2026-12-20). An exact comparison on 2018-2022 found three whitespace-only differences in 28,051 cells and no others.
Citation metadata: `CITATION.cff`.

## Author

Kutluhan Gök, Sabancı University (Industrial Engineering).

## Extraction regression checks

[R] With the [extractor dependencies](src/extract/requirements.txt) installed,
run `python -B -m unittest discover -s tests` and
`python -B tests/mutations.py` from the repository root. These checks use
temporary repositories, synthetic fixtures and a fake age executable.
The mutation harness runs a clean suite, then alters a disposable copy
one guard at a time and reports the names of surviving changes.
