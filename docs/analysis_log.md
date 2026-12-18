# Analysis log

One entry per run. Columns: date, script, git commit, data, purpose, status.
"Exploratory" runs never replace the pre-specified primary analysis.

| Date | Script | Commit | Data | Purpose | Status |
|---|---|---|---|---|---|
| 2026-12-18 | `prototype/make_one_dataset.py` + `check_equivalence.py` | untracked | synthetic (world seed 0, sim seed 1, true RR 1.10) | Re-create the model-equivalence dataset; confirm pyfixest coefficient and SEs match protocol E.4.1, and add a package-free conditional-likelihood check. R side (`equiv.R`) not re-run: R not installed in this environment | exploratory, synthetic |
| 2026-12-18 | `prototype/summarize.py` on stored `results/sims*.jsonl` | untracked | synthetic Monte Carlo output (not re-simulated) | Re-summarise stored output; every row of protocol E.4.2 matches | exploratory, synthetic |

No run so far touches real incident data joined to real weather.
