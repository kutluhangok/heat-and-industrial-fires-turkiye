# Hot days and reported industrial fires in Türkiye

Are industrial fires more likely to be reported on unusually hot days? That is the question behind this
project. The incident data come from the yearly *Endüstriyel Yangınlar ve Patlamalar* reports of the
TMMOB Chamber of Chemical Engineers, Istanbul Branch (KMO), 2017–2025.

There are no real-data results here yet. So far the repository holds the study design, a simulation
that tests the method, the code that reads the KMO tables, and a log of everything I looked at before
locking the analysis.

An earlier exploratory project on the same reports is at
[turkiye-industrial-fires](https://github.com/kutluhangok/turkiye-industrial-fires). It used simple
province-level correlations. This repository starts over with a design that can actually separate heat from
season, place and reporting.

## The idea

For each fire I compare the weather on the day it happened with the weather on other days in the same
month, on the same weekday, at the same place. If hot days show up among fire days more often than chance
allows, that is an association. In practice this means a conditional Poisson model, which is the same as a
time-stratified case-crossover design.

The exposure is how much hotter the day was than normal for that place and date: the two-day mean of the
ERA5-Land daily maximum temperature minus the local day-of-year average, per +5 °C. Only fires from May to
September count, and each one needs a day-level date and at least a district.

The important caveat is that KMO's list is not a full count of fires. It is assembled from newspapers,
information requests to some fire departments, insurers and İSİG, and which sources contribute changes from
year to year. So any result is about fires that *got reported*. Heat could change how many fires happen, or
how many of them make the news, and this data alone cannot fully tell the two apart. The protocol works
through this in [§C](docs/protocol.md#c-formal-ascertainment-model).

I am not making claims about trends, about which provinces are riskier, or about heat *causing* fires.

## What the simulation says

These numbers come from fake data and describe how the method behaves, not what the real data will show.

- Three implementations (conditional Poisson, conditional logit, `pyfixest`) give the same coefficient.
  `pyfixest`'s default standard error is about 14 % too large here unless you pass
  `ssc=pf.ssc(k_fixef="none")`.
- Using raw temperature with month strata produced a false positive (RR ≈ 1.03 under no effect). Using the
  anomaly from the local normal fixed it.
- With roughly 1,850 summer fires, the smallest effect I could reliably detect is about RR 1.16 per +5 °C.
  So this will be an estimation study that can rule out large effects, not a test of small ones.

## The 2025 holdout

I chose this question after the 2025 report came out, and I had already looked at simple weather–fire
correlations for 2017–2024. To keep at least one year honest, the 2025 table was extracted once from a
tagged version of the code (`ek1-v1.0`) and encrypted. Only its SHA-256 sits in the repository
([`data/sealed/`](data/sealed/)). It will not be matched to any weather data until the analysis plan is
registered. Everything seen before that point is listed in [`docs/DISCLOSURE.md`](docs/DISCLOSURE.md).

## What's in here

| Path | What it is |
|---|---|
| [`docs/protocol.md`](docs/protocol.md) | The study protocol (draft, not yet registered) |
| [`docs/DISCLOSURE.md`](docs/DISCLOSURE.md) | What I had seen, and when, before the analysis was locked |
| [`docs/analysis_log.md`](docs/analysis_log.md) | Every code run, with date, inputs and purpose |
| [`docs/codebook.md`](docs/codebook.md) | Fields produced by the extractor and how they are built |
| [`docs/extraction_summary.md`](docs/extraction_summary.md) | Row counts and checks for the extracted tables |
| [`src/extract/`](src/extract/) | Reads the Ek-1 tables from the PDFs; also seals and verifies 2025 |
| [`tests/`](tests/) | Tests on synthetic data, plus a mutation harness |
| [`prototype/`](prototype/) | The simulation and the model-equivalence checks |
| [`data/sealed/`](data/sealed/) | The 2025 digest, its manifest and the public encryption keys |

## Data

The KMO reports and anything extracted from them stay on my machine. The reports have no reuse statement
and I don't have written permission to redistribute them or row-level data derived from them, so neither is
in this repository. Company and person names are never published.

## Running things

The simulation checks:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd prototype
python make_one_dataset.py one_dataset.csv
python check_equivalence.py one_dataset.csv     # expect b = 0.169132 in every row
python summarize.py results/sims.jsonl results/sims2.jsonl results/sims3.jsonl
Rscript equiv.R                                 # optional, needs R with gnm, survival, sandwich
```

The full Monte Carlo (`sim_run.py`) takes much longer; its stored output is in `prototype/results/`.

The extractor tests, from the repository root with
[`src/extract/requirements.txt`](src/extract/requirements.txt) installed:

```bash
python -B -m unittest discover -s tests
python -B tests/mutations.py
```

Both use synthetic inputs only. Running the extractor itself needs the KMO PDFs, which are not included.

## AI assistance

I used AI assistants (Claude and Codex) to draft code and text and to review each other's work. I checked
the results and I am responsible for everything here.

## Licence and citation

Code is MIT ([`LICENSE`](LICENSE)); documents and result tables are CC BY 4.0
([`LICENSE-docs.md`](LICENSE-docs.md)). The extractor depends on
[PyMuPDF](https://github.com/pymupdf/PyMuPDF#licensing), which is licensed under AGPLv3 or a commercial
licence. To cite this work, see [`CITATION.cff`](CITATION.cff).

Kutluhan Gök, Sabancı University (Industrial Engineering)
