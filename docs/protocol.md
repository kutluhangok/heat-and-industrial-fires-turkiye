# Weather and reported industrial fires in Türkiye — study protocol (draft)

**Version:** 2.1 (public draft) · **Date:** 2026-12-18 · **Author:** Kutluhan Gök, Sabancı University

**Status.** Draft. This protocol is **not yet registered**. It becomes a pre-analysis plan only when a registration
link and date are recorded in `DISCLOSURE.md`. Section letters follow the author's working protocol; sections that
were internal planning notes are omitted, so the lettering has gaps (A, K, M, N).

**What this document is.** A design for estimating the association between daily maximum-temperature anomalies and
fires *reported* in the KMO İstanbul industrial fire registry (2017–2025). No real-data estimate exists yet.
Numbers in §E come from a **synthetic** simulation and do not describe the real registry.

**Evidence labels**

| Label | Meaning |
|---|---|
| **[V]** | Checked against the linked source (see the audit note below) |
| **[P]** | Verified by running the code in `prototype/` |
| **[U]** | Not verified; check before relying on it |
| **[R]** | Methodological recommendation (author's judgement) |

**Audit note.** [V] labels in an earlier draft were assigned during drafting. They are being re-checked against primary
sources; see the changelog at the end of this file for what changed.

---

## B. Question and allowed claims

| Item | Specification |
|---|---|
| **Primary title** | *Hot days and reported industrial fires in Türkiye, 2017–2024: a time-stratified case-crossover study with exposure-blinded temporal validation* (planned; to be pre-registered) |
| **Primary research question** | In May–September 2017–2024, is the lag 0–1 mean **daily maximum temperature anomaly** (°C above the local day-of-year normal) at a fire's district associated with the daily rate of **industrial fires reported in the KMO İstanbul registry**? The comparison is with other same-weekday days of the same month at the same location. |
| **Allowed claim** | "On hotter days, the rate of industrial fires entering a press-and-FOI registry was [X% higher per +5 °C (95% CI …)]. This association combines any effect on fire occurrence with any effect on the probability that a fire is recorded. Under [stated condition], it equals an effect on occurrence." |
| **Forbidden claim** | "Heat causes X% more industrial fires in Türkiye"; any attributable-burden number; any statement about trends or between-province risk; "replicated in 2025". |
| **Primary outcome** | Daily count of KMO-recorded **fires** (not explosions) per location, warm season |
| **Secondary outcomes** | (1) Fires + explosions; (2) explosions (descriptive); (3) fires with ≥1 casualty (outcome subtype, used to probe ascertainment); (4) all-year exposure–response via DLNM; (5) dryness (VPD) and wind models; (6) holiday-shutdown association |

---

---

## C. Formal ascertainment model

### C.1 Latent and observation processes

Let *l* index location, *t* date, *s(l,t)* the time stratum (location × year × month × weekday), and *W_lt* the weather vector.

**Latent occurrence.**

  N_lt ~ Poisson(λ_lt),  log λ_lt = a_s + f(W_lt) + h(H_t)

where *H_t* is the holiday/calendar state. Each latent fire *i* carries a severity class *k* ∈ {1,…,K}, with

  P(k | W_lt) = p_k(W_lt)

since wind or dryness can make fires larger.

**Registry inclusion.** Each fire is independently included with probability

  π_i = ρ_{c(l,y)} · q_k · g(W_lt, D_t)

| Factor | Meaning |
|---|---|
| ρ_{c(l,y)} | Province-year channel factor (fire department contributed or not) |
| q_k | Severity-dependent visibility / newsworthiness |
| g(·) | Day-level factor: weather-driven visibility, plus national news pressure *D_t* (e.g., wildfire days) |

Thinning a Poisson process keeps it Poisson, so

  Y_lt ~ Poisson(μ_lt),  μ_lt = e^{a_s} e^{f(W_lt)} e^{h(H_t)} · ρ_c · Σ_k p_k(W_lt) q_k g(W_lt, D_t)

**Date misclassification.** The recorded date is *t + δ*, with δ ∈ {0, +1} (press date). Treated in §E.

### C.2 What the conditional likelihood sees

Conditioning on the stratum total gives a multinomial over the days in *s*, with probabilities μ_lt / Σ_{t'∈s} μ_lt'. Every factor constant within *s* cancels:
- a_s
- ρ_c, because contributing status is fixed per province-year and strata nest within year-month

For a contrast W vs W*, the identified log rate ratio is

  β_rep(W, W*) = [f(W) − f(W*)] + Γ(W, W*),

  Γ(W, W*) = log { Σ_k p_k(W) q_k g(W,D) / Σ_k p_k(W*) q_k g(W*,D) }

### C.3 Identification results

**(a) Effect on true incidence.** β_rep = f(W) − f(W*) iff Γ ≡ 0. Sufficient conditions are:
- (i) g does not depend on W, i.e., no weather-driven visibility or news pressure given severity; **and**
- (ii) either q_k is constant across k (inclusion does not depend on severity) **or** p_k does not depend on W (weather does not shift severity).

Condition (ii) fails in the most plausible world: wind enlarges fires, and larger fires are more newsworthy. So (a) is **not** the default.

**(b) Effect on reported incidence.** β_rep is identified under A1 alone: no within-stratum covariation of W with other determinants of μ, beyond adjusted holidays. This is a causal effect of weather on the registry-count process. Weather is not assigned by humans, so A1 is plausible, but it is not policy-relevant by itself.

**(c) Mixture.** In general, β_rep = occurrence effect + Γ, and Γ can have either sign:
- **Γ > 0:** hot or windy days make fires bigger and more visible.
- **Γ < 0:** hot, dry days are wildfire days in Türkiye and crowd industrial fires out of the news. This crowd-out mechanism is documented for disasters [V](https://econpapers.repec.org/RePEc:oup:qjecon:v:122:y:2007:i:2:p:693-728.). Its relevance here is [R] a hypothesis.

**Partial identification strategies [R]:**
1. **Bias analysis.** Report β_true = β_rep − Γ over a pre-specified grid Γ per +5 °C ∈ {−log 1.05, −log 1.02, 0, +log 1.02, +log 1.05}.
2. **Near-complete subsets.** If q_k ≈ 1 for fatal fires (deaths are almost always reported), the fatal-fire estimate identifies the occurrence effect *for fatal fires*. This is a different estimand, but a clean one.
3. **Channel contrast.** If per-record source data exist, records from fire departments in contributing province-years have g ≈ 1 by construction: department logs do not depend on news pressure. Their estimate approximates the occurrence effect among fires meeting KMO's inclusion filter. Without per-record channel data, comparing contributing and non-contributing province-years confounds ascertainment with regional heterogeneity. This is reported as exploratory only.
4. **Date-level placebo.** A national news-pressure factor *D_t* correlated with weather shows up as an association with *distant-location* weather on the same date (§F).

### C.4 DAGs and variable classification

**DAG A — occurrence**

```
Season/location/weekday (stratum) ──► Synoptic state S ──► T (Tmax), Td (dew point), P (precip), U (wind), cloud
Stratum ──► N (latent fires)
T ──► N   (heat stress, equipment temperature, self-heating)
Td ──► N  (via humidity/electrostatics; RH = g(T, Td))
P ──► N   (wets outdoor stock)
U ──► N   (ember spread, small fires growing)
Holidays H ──► N   (activity, unattended plants);  H ⟂ S
```

**DAG B — ascertainment**

```
N ──► Severity Z ◄── U, VPD   (weather enlarges fires)
Z ──► Visibility/Newsworthiness ──► Press record ──► Registry Y
S ──► National news pressure D (wildfires, storms) ──► Press record
Province-year channel C (fire dept contributed) ──► Registry Y   (constant within stratum)
Fire-department log (independent of D) ──► Registry Y
Recorded date = event date + δ (press lag)
```

**Variable classification**

| Variable | Primary estimand (total hot-day contrast) | Secondary estimand (temperature holding Td, P fixed) | Ascertainment role |
|---|---|---|---|
| Tmax (lag 0–1) | Exposure | Exposure | Also raises Γ via visibility? (unknown sign) |
| Dew point, precipitation | Part of the co-varying weather bundle; **not adjusted** | Adjusted (they share the synoptic cause S, i.e., a backdoor path) | P may lower visibility |
| Relative humidity, VPD | Partly a mediator (T → RH↓); not adjusted | **Not adjusted** (deterministic function of T and Td; adjusting is over-control) | — |
| Wind | Co-varying; not adjusted | Optional adjustment | Strong Γ candidate (spread → newsworthiness) |
| Location, year, month, weekday | Confounders, removed by design | Same | ρ_c removed |
| Holidays, bridge days | **Precision variables** (independent of weather; prognostic for N); adjusted | Same | May change press staffing |
| Ramadan | Precision / sensitivity | Same | — |
| Casualties, cause, ignition source, equipment | **Post-outcome**; never adjusted | Same | Used only to define outcome subtypes |
| Facility type, sector | Pre-exposure attribute (modifier); recorded after the event; missingness may depend on severity and source | Same | Missingness bias |
| Contributing status | Constant in strata | Same | Effect modifier of Γ |

---

---

## D. Analysis plan

### D.1 Confirmatory model (one coefficient)

**Population.** KMO-recorded **fires**, 2017–2024, with day-precision date, occurring **1 May – 30 September**, and location known at district (G4) or better. Province-only records (G5) enter the primary analysis with province as their location unit. They are excluded in a sensitivity analysis.

**Exposure.** The anomaly of lag 0–1 mean Tmax from the location's day-of-year climatology, in °C, per +5 °C:

  X_lt = [ (Tmax_{l,t} − C_l(doy_t)) + (Tmax_{l,t−1} − C_l(doy_{t−1})) ] / 2

| Component | Definition |
|---|---|
| Tmax | Maximum of hourly ERA5-Land 2 m temperature over the **local** calendar day (UTC+3, i.e., 21:00 UTC of t−1 to 21:00 UTC of t) |
| C_l(doy) | Location-specific climatological Tmax for that day of year: 1991–2020 ERA5-Land, smoothed with 3 annual harmonics |
| Point | District centroid weighted by GHSL non-residential built-up surface (§D.5) |

This replaced absolute Tmax after the prototype showed within-month seasonal-trend bias (§E.4).

Hourly 2 m temperature is an instantaneous variable, so the accumulation convention does not apply to it. Precipitation (secondary models only) is accumulated from 00 UTC, and the 00 UTC value carries the previous day's total [V: the page copy checked was ERA5-Land documentation version 60 (Nov 2020); re-check against the current version](https://confluence.ecmwf.int/x/dQbhD).

**Model.**

  log μ_lt = α_{s(l,t)} + β·X_lt + θ₁·Holiday_t + θ₂·BridgeDay_t

| Element | Specification |
|---|---|
| Strata | location × year × month × weekday |
| Estimation | Conditional Poisson (stratum fixed effects conditioned out) |
| Software | `pyfixest.fepois(..., ssc=pf.ssc(k_fixef="none"))` or R `gnm(..., eliminate=stratum)`. Both must agree to 6 decimals [P] |

**Primary SE.** Cluster-robust (CR1) by **calendar year-month**: 40 clusters (5 months × 8 years).
- Strata are nested in year-months, so FE do not enter the small-sample correction.
- Year-month clusters absorb same-day spatial correlation (heatwaves, national shocks) and within-month autocorrelation.

**Co-reported CI.** Year-month block bootstrap, B = 2,000 percentile intervals. Resampling whole year-months keeps every stratum intact. Week blocks would split strata.

**Reported quantity.** RR per +5 °C = exp(β̂), with 95% CI. Plus a TOST equivalence test against SESOI = RR 1.05 (equivalence region [0.952, 1.05]).

**Holiday list.** Official public holidays and bayram days from Resmî Gazete, plus government-declared administrative-leave bridge days. The list is frozen in the PAP.

### D.2 Why this exposure scale

| Option | Within-stratum contrast it measures | Pooling across climates | Verdict |
|---|---|---|---|
| **Day-of-year anomaly in °C, warm season only** | Hotter than the local normal for that date, in °C. Removes the within-month seasonal trend that month strata leave behind | Common per-°C slope assumed. Mechanisms act in °C, and within-stratum anomaly SDs are similar across regions. Restricting to May–September keeps it a heat contrast, not a "warm winter day" contrast | **Primary** |
| Absolute Tmax per +5 °C | Same contrast **plus** the within-month seasonal trend | As above | Sensitivity. The prototype showed bias toward RR > 1 when incidence and temperature both trend within the month (§E.4) |
| Location annual percentile | Same ranking within location (monotone transform); linear-in-percentile = nonlinear in °C | Encodes an *adaptation* hypothesis (relative heat matters). Mixes very different °C ranges per percentile point | Secondary (adaptation hypothesis) |
| Location-month percentile | "Unusually warm for this month", rescaled by month-specific SD | Scale changes by month, so the coefficient has no single °C meaning. All-year it would also turn a warm January day into "95th percentile" | Reject |
| Extreme-heat indicator (≥ location 95th annual pct) | Threshold contrast | Few exposed days, arbitrary threshold, power loss | Secondary |

**Why restrict to the warm season.** The all-year exposure–response is plausibly U- or J-shaped. U.S. residential heating fires peak in winter [V](https://www.usfa.fema.gov/downloads/pdf/statistics/fa-236.pdf). A single linear term across the year would average opposite mechanisms. Within May–September a linear term is defensible, and the DLNM checks it.

### D.3 Secondary model (DLNM, exploratory)

- All-year, same strata.
- Cross-basis: natural spline on Tmax (°C), knots at the pooled 50th and 90th percentiles; natural-spline lag basis over 0–7 days, 2 internal knots at log-equal spacing.
- Precipitation and dew point adjusted (secondary estimand).
- Software: R `dlnm` [V](https://cloud.r-project.org/web/packages/dlnm/refman/dlnm.html) with `gnm(eliminate=)` or `clogit`.
- `dlnm` has not been tested yet. Verify `crossbasis` + `gnm(eliminate=)` with `crosspred` on real data [U].
- Region-specific fits pooled with `mixmeta`.
- Labelled exploratory. No p-values in the abstract.

### D.4 Covariates

| Model | Covariates |
|---|---|
| Confirmatory | Holiday and bridge-day indicators only |
| Secondary (temperature-per-se) | Adds lag 0–1 dew point (linear) and precipitation (0 / 0–5 / >5 mm) |
| Not adjusted anywhere | RH, VPD (functions of T and Td), and all post-outcome variables |

### D.5 Location and exposure assignment

**Candidate points**

| Candidate | Error type relative to the true plant location | Expected behaviour |
|---|---|---|
| District geometric centroid | Mixed. Systematic offset in large or mountainous districts (elevation/coast) plus anomaly noise | Can bias either way (see below) |
| Population-weighted centroid | Pulls toward residential cores, usually away from industry | Worse than industrial-weighted for OSB plants [R] |
| **Industrial (GHSL NRES) built-area-weighted centroid** | Closest proxy without event-level geocoding | **Primary** |
| Exact event point (G1/G2) | Small | Gold standard for the subset |
| 3×3 ERA5-Land cell mean around the point | Berkson-type smoothing | Sensitivity |

**How exposure error behaves in this design.** The same assigned point supplies case-day and control-day exposure. So only the error in the **within-stratum anomaly** matters. Write the assigned anomaly as

  x̃ = c·x + e

where c = cov(x̃, x) / var(x) is the scale factor and e is independent noise.

- **Classical-type noise** (e independent of x): attenuation toward the null, by λ = cov(x, x̃) / var(x̃).
- **Berkson-type** (assigned value is an area mean and the true value scatters around it independently): little bias in a log-linear model when the scatter is small; larger variance.
- **Scale mismatch** (c ≠ 1): bias factor 1/c in either direction.
  - Inland centroid vs coastal plant: inland anomalies are larger (c > 1), so β is attenuated.
  - The reverse inflates β.
  - This is why "error always attenuates" is false.
- **Differential error:** if location precision depends on severity or source (large fires better located) *and* subgroup analyses are run by those attributes, subgroup contrasts are biased.

**Pre-specified checks [R]:**
1. In the G1/G2 subset, compute the regression-calibration factor λ̂ = cov(x_point, x_assigned) / var(x_assigned) from within-stratum anomalies.
2. Report the primary β with and without division by λ̂.
3. Re-estimate the primary model with each candidate point.

### D.6 Effect modification (exactly three)

Each modifier needs ≥150 warm-season fire events per level, or it is not estimated. Report the per-level RR and a Wald test of heterogeneity. No other subgroup plot.

| Modifier | Mechanistic reason | Status of the variable | Missingness concern |
|---|---|---|---|
| Outdoor storage / waste / recycling vs other facility types | Self-heating and solar loading of stockpiles. Counter-evidence exists: an Austrian monitoring study found spontaneous ignition not markedly seasonal [V](https://pureadmin.unileoben.ac.at/portal/files/10909302/AC16727857.pdf) | Pre-exposure attribute, recorded after the event | Missing type likely more common for small, press-only fires. Analyse "unknown" as its own level |
| Fire-department-contributing vs non-contributing province-years | Probes Γ (ascertainment) | Constant within strata | Endogenous contribution; descriptive interpretation |
| Climate region (e.g., Marmara/Black Sea vs Aegean/Mediterranean vs interior) | Adaptation, baseline heat | Fixed | None |

### D.7 Missing data

| Problem | Handling |
|---|---|
| Month-only dates | Excluded; count reported |
| District missing | Province location (G5) in primary; excluded in sensitivity |
| Facility type missing | "Unknown" level |
| Coastal points on ERA5-Land sea cells | Nearest land cell |
| No imputation | Of any post-outcome field |

### D.8 Decision-free reporting plan

**Rules**
- Every pre-specified estimate is reported with its 95% CI, whatever its value.
- No "significant / not significant" language.

**Interpretation grid** (descriptive labels, not decisions)

| Pattern of the primary 95% CI | Label |
|---|---|
| Entirely above 1.05 | "compatible only with associations larger than the SESOI" |
| Includes 1, inside [0.952, 1.05] (TOST passes) | "practically equivalent to no association at the SESOI" |
| Includes 1 and extends beyond the SESOI | "inconclusive" |
| Excludes 1 but overlaps the SESOI | "positive association, magnitude uncertain" |

**Specification curve.** One row per specification, with the assumption it probes:

| Specification | Assumption probed |
|---|---|
| Lag 0, lag 0–1, lag 0–3 | Timing / date error (A4) |
| Anomaly vs absolute vs percentile exposure | Seasonal-trend confounding; pooling / adaptation |
| District-weighted vs geometric vs exact point vs 3×3 | Exposure error |
| With vs without G5 records | Location missingness |
| Fires only vs fires + explosions | Outcome definition |
| Contributing vs non-contributing province-years | Ascertainment Γ |
| Fatal-only subtype | Γ ≈ 0 subset |
| Excluding 2017 (press-only) and 2020 | Regime / COVID |
| Adding dew point + precipitation | Estimand switch |
| Adding wind | Visibility channel |

Plot all estimates with CIs, ordered. Discuss which choices move the estimate.

---

---

## E. Simulation study design

### E.1 Purpose

The simulation study must establish four things before the confirmatory analysis is run:
1. Type-I error and CI coverage of each SE method under realistic dependence.
2. Power at the SESOI and at other effect sizes.
3. Bias from date misclassification and exposure error.
4. How weather-dependent ascertainment maps onto β_rep.

### E.2 Plasmode design on real data (not yet run) [R]

1. **Skeleton.** Real 2017–2024 location × date grid; real ERA5-Land X_lt; real holiday calendar.
2. **Baseline.** Observed stratum totals of real fires, or a smoothed version. For each replicate, redistribute each stratum's events across its days with multinomial probabilities

  ∝ exp(β·X_lt + γ·X_lt) · u_t · dow_t

   where u_t is a date-level gamma frailty shared across locations. This represents national shocks and news pressure, with variance v.
3. **Grid.**

| Factor | Levels |
|---|---|
| RR per +5 °C (β) | 1.00, 1.02, 1.05, 1.10 |
| Ascertainment γ | −log 1.05, 0, +log 1.05 |
| Date-shift share δ | 0, 0.15, 0.30 |
| Frailty variance v | 0, 0.1, 0.3 |
| Exposure assignment | Exact, district-weighted, province |

4. **Replicates.** 1,000 per cell for β = 1.00 and β = 1.05 (type-I and SESOI cells); 500 otherwise.
5. **Metrics.**
   - Bias and empirical SD of β̂.
   - Mean model SE vs empirical SD (calibration).
   - 95% CI coverage.
   - Rejection rate (type-I or power).
   - TOST equivalence power at β = 1.00.
   - Distribution of the 2025 validation statistics (κ, ΔLL) under each scenario. This fixes what values are "expected" before 2025 exposure is unblinded.
6. **Monte Carlo uncertainty.** Report the MC standard error of every metric. For coverage at 95% with 1,000 reps, MCSE ≈ 0.7 pp.

### E.3 Exposure-error and reporting sub-studies [R]

- **Exposure error.** In the G1/G2 subset, generate outcomes using exact-point exposure and fit using assigned exposure. Report the empirical attenuation or inflation, and compare it with λ̂.
- **Reporting selection.** Thin a synthetic "complete" list with π ∝ q_k·exp(γ·X), with severity shifted by wind. Show the map from (β, γ, q) to β_rep, and check that the fatal-only subset recovers β when q_fatal ≈ 1.

### E.4 Prototype results (synthetic world) [P]

**Caveat.** These are synthetic data: 150 locations; AR(1) weather with a shared synoptic component; location seasonal cycles; date-level gamma frailty; ~3,400 events in 2017–2024. They show what the method does. They are **not** a power estimate for the real registry. The real plasmode study (§E.2) replaces them.

Code: `sim_core.py`, `sim_run.py`, `summarize.py`, `equiv.R`, `make_one_dataset.py`, `check_equivalence.py` (all in `prototype/`).

**E.4.1 Implementation equivalence** (one synthetic dataset; 3,399 events; 3,272 informative strata)

| Implementation | β̂ (log RR per +5 °C) | SE |
|---|---|---|
| R `gnm(..., eliminate=stratum, family=poisson)` | 0.169132 | 0.034821 |
| R `gnm(..., family=quasipoisson)` | 0.169132 | 0.034870 (dispersion 1.003) |
| R `survival::clogit`, individual case-crossover, exact | 0.169132 | 0.034821 |
| R `clogit`, default approximation | 0.169132 | 0.034821 |
| `pyfixest.fepois`, iid, **default ssc** | 0.169132 | **0.039611** (inflated) |
| `pyfixest.fepois`, iid, `ssc(k_fixef="none")` | 0.169132 | 0.034821 |
| `pyfixest` CRV1 by year-month (default or `k_fixef="none"`) | 0.169132 | 0.030091 / 0.030090 |
| R `sandwich::vcovCL` on `gnm(eliminate=)` | — | **Error** (object not supported) |
| R `glm` + stratum dummies + `vcovCL(HC1)`, 2017–18 subset | 0.218877 | 0.054315 |
| `pyfixest` CRV1, same subset, `k_fixef="full"` / `"none"` | 0.218877 | 0.054315 / 0.047739 |

**Conclusions from E.4.1**
- Coefficients are identical across all implementations.
- `pyfixest`'s default iid SE counts the ~3,300 conditioned-out strata as parameters, inflating SE by √(n/(n−k)) ≈ 1.14.
- R `vcovCL(HC1)` on a dummy-variable glm does the same.
- For conditional Poisson, use `k_fixef="none"`, or cluster-robust SEs where strata are nested in clusters.

**E.4.2 Monte Carlo results** (500 reps per scenario unless noted; fixed synthetic weather; date frailty variance 0.1 unless noted)

| Scenario | True RR / +5 °C | Exposure | Mean events | Mean RR̂ | Bias (log) | Emp. SD | Coverage: iid (k=0) | Coverage: CR year-month | Rejection of RR=1 (CR year-month) |
|---|---|---|---|---|---|---|---|---|---|
| Null, all-year, **no seasonal baseline** | 1.00 | absolute | 3,402 | 1.002 | +0.002 | 0.034 | 0.954 | 0.962 | 0.038 |
| Null, all-year, seasonal baseline | 1.00 | absolute | 3,400 | **1.028** | **+0.027** | 0.038 | — | 0.870 | **0.130** |
| RR 1.02, warm season (300 reps) | 1.02 | absolute | 1,781 | 1.040 | +0.019 | 0.054 | — | 0.923 | 0.123 |
| RR 1.05, warm season | 1.05 | absolute | 1,842 | 1.070 | +0.019 | 0.049 | — | 0.944 | 0.250 |
| RR 1.10, warm season | 1.10 | absolute | 1,939 | 1.121 | +0.019 | 0.049 | — | 0.940 | 0.618 |
| RR 1.10, warm, **30% of events dated +1 day** | 1.10 | absolute | 1,939 | 1.117 | +0.015 | 0.049 | — | 0.942 | 0.590 |
| Null occurrence, **ascertainment RR 1.10** (300 reps) | 1.00 | absolute | 1,938 | **1.121** | +0.114 | 0.049 | — | 0.377 | **0.623** |
| Null, warm season | 1.00 | **anomaly** | 1,738 | 0.994 | −0.007 | 0.055 | 0.956 | 0.954 | 0.046 |
| RR 1.05, warm season | 1.05 | **anomaly** | 1,842 | 1.045 | −0.005 | 0.052 | 0.944 | 0.946 | **0.108** |
| RR 1.10, warm season | 1.10 | **anomaly** | 1,939 | 1.091 | −0.008 | 0.051 | 0.942 | 0.942 | **0.382** |
| Null, warm, anomaly, **frailty variance 0.3** | 1.00 | anomaly | 1,739 | 0.993 | −0.007 | 0.064 | **0.892** | 0.928 | 0.072 |

Monte Carlo SE of coverage ≈ 1 pp (500 reps).

**What the prototype changed in the protocol**

1. **Within-month seasonal-trend bias.** With absolute Tmax, month strata do **not** remove confounding by within-month seasonal trends when both incidence and temperature rise or fall through the month (spring/autumn). The synthetic null gave RR̂ ≈ 1.03 and 13% false rejections. Expressing exposure as the **anomaly from the location's day-of-year climatology** removed the bias. The confirmatory exposure is therefore changed to the °C anomaly (§D.1–D.2). Restricting to the warm season keeps it a *heat* contrast.
2. **SE methods.** Under moderate date-level shocks, model-based (k=0), year-month-clustered and date-clustered SEs all gave ≈95% coverage. Under strong shocks (frailty 0.3), iid coverage fell to 0.89 and CR year-month to 0.93 (40 clusters). Keep CR year-month as primary, with the year-month block bootstrap co-reported. The real-data plasmode must check coverage at the empirically estimated frailty.
3. **Power is low.** With ~1,850 warm-season events and a within-stratum exposure SD of ~2.2 °C (synthetic), the SE of log RR per +5 °C ≈ 0.052. Implications:
   - 80% minimum detectable effect ≈ exp(2.8 × 0.052) ≈ **RR 1.16 per +5 °C**.
   - Power at the SESOI (1.05) ≈ 0.11.
   - TOST equivalence at ±5% is essentially unattainable.
   - If the real data resemble this, the weather paper is an **estimation study that can rule out large effects**, not a confirmatory test at the SESOI. This feeds Gate 2 (§H).
4. **Date misclassification** of +1 day in 30% of events barely changed the lag 0–1 estimate (autocorrelated weather). This supports lag 0–1 as primary.
5. **Weather-dependent ascertainment** is indistinguishable from an occurrence effect in the main estimate: an ascertainment-only RR 1.10 produced RR̂ 1.12 with 62% "significant" results. Only the subset and channel strategies in §C.3 can separate them.

---

---

## F. Controls and falsification tests

| Test | Target bias | Validity condition | Status |
|---|---|---|---|
| **Distant leads**: Tmax mean at days +7…+10, entered jointly with X (lag 0–1) | Residual confounding, date errors | Partial correlation of the lead with X within strata must be small. Compute it on real ERA5-Land first; use the test only if \|r\| < 0.2 [R] | Kept (modified) |
| +1…+3 day leads | — | Fails: heatwave autocorrelation | **Dropped** |
| **Distant-location weather placebo**: X from a randomly assigned location ≥500 km away in another climate region, same dates, adjusted for local X | National date-level confounding (news pressure D_t, nationwide activity shocks) | Distant weather conditional on local weather has no plausible effect on local fires | **New** |
| **Synchronized within-stratum permutation**: within each year-month, permute same-weekday dates **jointly for all locations** (1,000×) | SE calibration under spatial dependence | Exchangeability of same-weekday dates within a month under the null | **New** (an event-level permutation would break date clustering and be anti-conservative) |
| **Plasmode injection** of known RR into real data | Pipeline bugs, attenuation | — | **New** (the only positive control) |
| Fatal-only subtype | Ascertainment Γ | q_fatal ≈ 1 | Kept as a probe, not a control |
| Lightning-coded incidents vs convective precipitation | — | Needs direct lightning data and enough coded events; neither verified | **Dropped** |
| Negative-control outcome | — | No temperature-insensitive incident class with adequate n has been identified | **None** (stated explicitly) |

---

---

## G. 2025 temporal validation protocol

### G.1 Terminology

| Term | Use |
|---|---|
| **Locked, exposure-blinded temporal validation** | 2025 |
| **Prospectively registered validation on unreleased data** | 2026 |
| Prospective / sealed replication / independent confirmation | Never used for 2025 |

### G.2 What has been seen, what remains unseen

| Item | Status |
|---|---|
| 2025 headline totals: 755 incidents (700 fires, 55 explosions), 20 deaths, 173 injuries; contributor list; qualitative "May–July increase" | **Seen** [V](https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf) |
| 2017–2024 simple weather–incident correlations | **Seen** (prior exploratory analysis) |
| This research question and design | Chosen *after* the 2025 report was public |
| 2025 incident-level Ek-1 joined to 2025 ERA5-Land exposure | **Unseen; can still be locked** |
| 2025 date × location distribution in relation to weather | Unseen |
| 2026 registry (expected around mid-2027, based on the June 2026 release of the 2025 report [U]) | **Unreleased; genuinely prospective with respect to data access** |

### G.3 Validation statistics (no binary success label) [R]

1. Report β̂_A (2017–24) and β̂_B (2025), each with its CI.
2. Difference δ = β̂_B − β̂_A, with 95% CI (independent samples) and a two-sided heterogeneity z-test.
3. Pooled inverse-variance estimate, plus a refit on 2017–2025.
4. **Calibration slope κ.** Fit log μ = α_s + κ·(β̂_A·X) on 2025. Interpretation: κ ≈ 1 means the effect transports; κ ≈ 0 means no signal; report the CI.
5. **Held-out conditional log-likelihood gain** ΔLL = ℓ₂₀₂₅(β̂_A) − ℓ₂₀₂₅(0), with a year-month block-bootstrap CI.
6. Use the simulation (§E.2) to show the sampling distribution of κ and ΔLL under β = 1.00 and β = 1.05 at 2025's sample size. The reader then sees how informative one year can be. The prototype SE scales to roughly 0.052 × √(1850/≈350–400 warm-season fires in 2025) ≈ 0.11–0.12 per +5 °C [R: rough]. So 2025 alone **cannot** distinguish RR 1.00 from RR 1.15. That is the main reason no binary verdict is attached.

**Required disclosures in the paper:**
- the timing of question selection
- the prior exploratory correlations
- that 2025 totals were public

### G.4 Genuinely prospective arm (2026)

1. Register the frozen confirmatory model, code (tagged release + Zenodo DOI) and validation statistics on OSF **before** the 2026 KMO report appears.
2. When it appears, run the frozen pipeline once. Report §G.3 statistics for 2026 and the pooled 2025–2026 result.
3. Caveat: 2026 fires and weather have already occurred. "Prospective" refers to data access and analysis, not to event occurrence. A fully prospective test in the occurrence sense would be the 2027 calendar year.

---

---

## H. Two-gate decision tree

**Gate 1 — Source-channel information** (do we have per-record channel: press / fire department / insurer / İSİG?)

| Gate 1 outcome | Action |
|---|---|
| **Available** (KMO shares it, or it can be reconstructed for ≥80% of records) | The weather paper keeps the channel-stratified analysis as a key secondary: department-sourced records ≈ g-free. The data paper adds the press-sensitivity sub-study (§I.3). |
| **Unavailable** | The weather paper proceeds with "reported" language only. Contributing vs non-contributing appears only as an exploratory modifier. The data paper drops any under-ascertainment estimate. |

*Update 2026-12-18:* the 2024 draft Excel carries a per-record source column (fire department, other agency or news URL), so channel information exists for at least that year. Its provenance is undocumented and, in that year, whether ignition source is recorded depends strongly on the channel (known for 161 of 470 fire-department-sourced rows but 9 of 250 press-sourced rows [P, counted by script]). Gate 1 is therefore partly open, for one year only, until KMO confirms the file's status. |

**Gate 2 — Simulation-based minimum detectable effect** (real skeleton and real ERA5-Land; not yet run)

| MDE₈₀ per +5 °C | Action |
|---|---|
| ≤ 1.10 | Proceed as a confirmatory test (power at the SESOI still reported) |
| 1.10–1.20 | **Estimation study.** Report the CI and which effect sizes it excludes. No confirmatory hypothesis test is claimed. Pool with 2025–2026 when available. |
| > 1.20 | Weather analysis becomes a section of the data paper. Revisit after 2026 data. |

The synthetic prototype gave MDE₈₀ ≈ 1.16 (§E.4), so the **estimation-study branch is the most likely**. With 2025–2026 added (~+700–800 warm-season fires), the SE would fall by roughly √(1850/2600), giving MDE₈₀ ≈ 1.13 [R: rough].

**After the analysis** (interpretation, not a stopping rule)

| Result | Paper framing |
|---|---|
| Heat association robust across the specification curve, present in department-sourced or fatal subsets | "Association with reported fires, consistent with an occurrence effect" |
| Association appears only in non-contributing/unknown-source (press-dominated) province-years or non-fatal fires | Frame as an **ascertainment finding**: hot days change what enters a press-based registry. This is itself publishable and directly relevant to registries like KMO's. |
| Null with narrow CI (TOST passes) | "No association larger than the SESOI." Publish as an informative null. |
| Null with wide CI | Estimation-only report. Defer the confirmatory claim to the 2026 prospective arm and pooled data. |

---

---

## I. Data descriptor: planned content

### I.1 Content

1. Incident-level registry 2017–2025, harmonised across the nine KMO reports, with a frozen codebook and provenance fields:
   - report year, page/row reference
   - extraction method
   - date precision flag
   - location tier and confidence
   - duplicate cluster ID
2. **Province × year contributor matrix** transcribed from each report's contributor table, with the explicit caveat that "no incidents" and "no reply" are not distinguished publicly [V](https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf).
3. District-level location for all records, finer tiers where validated. Validation sample metrics (§I.2).
4. Technical validation:
   - extraction accuracy on a double-keyed 10% sample
   - date audit against original news on 150 records
   - duplicate-detection precision
   - inter-coder κ for facility type
5. Descriptive tables of **reported** counts by year, province, facility type and contributor status. **No** trend or risk claims.
6. Public release:
   - district-level coordinates
   - no company names or person data
   - restricted version on request
   - licence agreed with KMO

### I.2 Geocoding pipeline order [R]

1. Deterministic Turkish normalisation (locale-correct casing, ASCII-folded twin, abbreviation table).
2. Exact match to the official province/district dictionary.
3. OSB/KSS gazetteer match: OSM industrial polygons + OSBÜK names; Ministry boundaries if obtained.
4. Blocked fuzzy matching (province-blocked).
5. LLM **verbatim-span** extraction, only for records still unresolved. Spans must be exact substrings; no coordinates from the LLM.
6. Manual adjudication of the remainder.
7. NER fine-tuning **only if** >15% of records remain unresolved after steps 1–6 in a 300-record pilot.

"Independent agreement" may count only sources with independent lineage. Overture buildings already conflate OSM, Esri, Google and Microsoft footprints [V](https://docs.overturemaps.org/guides/buildings) (OSM first, then Esri, authoritative sets, then Microsoft and Google ML sets).

### I.3 What would be needed to estimate press under-ascertainment (not currently available)

1. Per-record source channel.
2. Record-level overlap between press-found and department-supplied incidents in contributing province-years.
3. KMO's response log separating zero-event replies from non-response.
4. Stable, documented inclusion rules for department records. Bursa 2019: 595 department records were filtered to 24 included [V](https://tes-is.org.tr/assets/view/userfile/2022e8d8e44fd11_ek_1.pdf). The 2025 report does not state its filter criteria [V](https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf).

With 1–4, the press-sensitivity estimate is P(press | department-recorded, severity) within contributing province-years. Without them, only "association between contribution and registry yield" may be reported.

---

---

## J. Official-source table

| # | Source (official) | URL | Resolution | Licence / access | Status | Unresolved risk |
|---|---|---|---|---|---|---|
| 1 | KMO İstanbul, *Endüstriyel Yangınlar ve Patlamalar Raporu* 2025 | https://kmo.org.tr/uploads/editor/2026-06-17-13-10-39-933169.pdf | Incident; annual report | **No copyright or reuse statement in the text of any of the nine reports** [V: text layers searched; logo images not ruled out] | [V] | **Redistribution permission must be obtained in writing.** No stated inclusion criteria [V]. 2018–2024 reports are not all located on kmo.org.tr yet; the 2019 report was verified only via a mirror (tes-is.org.tr) |
| 2 | KMO 2018 H1 report | https://www.kmo.org.tr/uploads/portal/resimler/ekler/db9589f749e405b_ek.pdf | — | Same | [V] | — |
| 3 | Contributor tables 2017–2025 | In each report | Province-year | Same | 2019 (12 provinces) and 2025 (8 provinces) [V]; 2017 press-only [V](https://tes-is.org.tr/assets/view/userfile/End%C3%BCstriyel%20yang%C4%B1nlar%20ve%20patlamalar.pdf); 2018: no table (İstanbul fire department and İSİG named in the text); 2020: 3 provinces; 2021: 3; 2022: 5; 2023: 5 (one replied it had no incident); 2024: 9 provinces plus AFAD and İSİG [U: extracted automatically, not yet hand-checked]. **The 2024 draft Excel has a per-record source column that does not match the contributor table** (a province with 122 records is not in the table; three listed provinces supply no records), so the table lists institutions the report thanks, not record suppliers | Comparability across years unknown; "no incidents" vs "no reply" not separated |
| 4 | ERA5-Land hourly (C3S) | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land · DOI 10.24381/cds.e2161bac | 0.1° (~9 km), hourly | CC-BY [V](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land) (licence stated on the CDS dataset page) | Variables used: 2 m temperature, 2 m dewpoint temperature, total precipitation, 10 m u/v wind. Accumulation convention: see §D.1 (documentation copy checked is old) | Daily-statistics product omits accumulated variables [V](https://www.ecmwf.int/node/37478); compute daily values from hourly |
| 5 | SGK monthly insured/workplace statistics (metadata document) | https://www.sgk.gov.tr/Download/DownloadFile?f=dd747308-588e-40a0-854a-1089e2089599.pdf&d=052fa159-65a5-4117-9dfc-8235b7dca01a | Province (Düzey 3), month, sector | Public | Published with province, sex and sectoral breakdowns [V] | **Province × NACE cross-tab not verified.** Bulletins list province tables and activity tables separately (secondary listing [V](https://www.alomaliye.com/2020/12/01/sgk-sigortali-istatistikleri-eylul-2020/)). Request the cross-tab via Bilgi Edinme |
| 6 | EPDK electricity sector reports | https://www.epdk.gov.tr/Detay/Icerik/3-0-24/elektrikyillik-sektor-raporu | Annual (*Gelişim Raporu* 2010–2025: PDF/Excel/Word); monthly link present | **No terms stated** [V] | Province × consumer-type table seen only in a 2016 monthly report (third-party copy) [V] | Confirm for 2017–2025 on epdk.gov.tr; clarify reuse terms |
| 7 | Türkiye admin boundaries COD-AB (source: General Command of Mapping) | https://data.humdata.org/dataset/cod-ab-tur | ADM0–2; 2023 | **Licence "Other", unspecified** [V](https://data.humdata.org/dataset/cod-ab-tur) | [V] | Licence ambiguity for redistribution. geoBoundaries (HDX) as fallback [U: licence] |
| 8 | OSB boundaries | Ministry of Industry and Technology, Sanayi Bölgeleri GM | Polygon | **Not open.** OSB zoning submissions must include .kmz/.kml files, so the Ministry holds digital boundaries [V](https://sanayi.gov.tr/assets/pdf/mevzuat/OSBImarPlaniSartnamesi.pdf?1738195200089=) | — | **Request under Law 4982**; fallback = OSM polygons [U: coverage] |
| 9 | GHSL GHS-BUILT-S R2023A (NRES 10 m, 2018) | https://human-settlement.emergency.copernicus.eu/ghs_buS2023.php | 10 m | CC BY 4.0 [V](https://registry.opendata.aws/ghs-built-s/) | [V: licence and 10 m NRES shown by the AWS registry; the official GHSL page shows neither] | 2018 snapshot only at 10 m |
| 10 | Overture Maps (Buildings ODbL; Places CDLA-Permissive 2.0) | https://docs.overturemaps.org | Vector | [V](https://overturemaps.org/?p=1003) | [V] | Not independent of OSM/Microsoft |
| 11 | OSM extract (Geofabrik) | https://download.geofabrik.de/europe/turkey.html | Vector | ODbL 1.0 [V] | [V] | Industrial polygon completeness |
| 12 | Nominatim (self-hosted) | https://operations.osmfoundation.org/policies/nominatim/ | — | Public server: bulk discouraged [V] | [V] | — |
| 13 | MGM station data (MEVBİS) | https://www.turkiye.gov.tr/mevbis-meteorolojik-veri-bilgi-satis-sunum-sistemi | Station | Paid [V](https://mgm.gov.tr/site/urunler.aspx?u=kalibre) | [V] | Cost |
| 14 | NASA Black Marble VNP46A3 (appendix only) | https://www.earthdata.nasa.gov/data/catalog/laads-vnp46a3-2 | 15″, monthly | NASA open | [U: old URL moved; new page returned 403 when checked] | — |

**Removed or downgraded from the earlier draft:** news articles as sources for KMO counts (replaced by the reports where available). İBB open-data fire statistics are kept only as context (aggregate 2017–2019).

**NTL appendix rules (if ever used):**
- Report both mean radiance and lit-area fraction (share of pixels above a noise floor).
- Integrated radiance (radiance × pixel area, summed) approximates total upward emission only under near-Lambertian, view-angle-corrected assumptions. Treat it as an index, not a physical total.
- No ρ threshold.
- State the OSB-polygon vs province (EPDK) aggregation mismatch explicitly.
- Interpret strictly as area-level illuminated activity.

---

---

## L. Literature scoping search

### L.1 Method (honest scope)

- **Engine:** a general web search engine over publisher, repository, indexing and agency pages. This is **not** a systematic search of Scopus, Web of Science or PubMed. A formal run is required before the novelty claim is final.

**Strings to run formally (Scopus TITLE-ABS-KEY / WoS TS):**

```
S1 ("industrial fire*" OR "factory fire*" OR "plant fire*") AND (temperature OR heat OR weather OR meteorolog*)
S2 ("waste" OR "recycling" OR landfill) AND fire* AND (temperature OR heat* OR season* OR weather)
S3 (natech OR "chemical accident*" OR "process safety" OR "hazardous chemical*") AND (temperature OR heatwave OR "extreme heat" OR meteorolog*)
S4 ("occupational injur*" OR "work-related injur*" OR "workplace accident*") AND (heat OR temperature) AND ("case-crossover" OR "time series" OR DLNM)
S5 ("case-crossover") AND (fire* OR explosion* OR "technological accident*" OR "industrial accident*")
S6 (news OR media OR press) AND (coverage OR "selection bias" OR underreport*) AND (accident* OR disaster* OR fire*) AND (weather OR "news pressure")
S7 (Turkey OR Türkiye) AND ("industrial fire*" OR "iş kazası" OR "occupational accident*") AND (temperature OR heat)
```

- **Inclusion:** primary empirical studies or systematic reviews, 2000–2026, any country. Outcome = fires, explosions, natechs, occupational injuries or accidents, or media/registry ascertainment of such events. Exposure = daily or short-term weather, or a quantitative seasonal analysis. Must include a quantitative estimate or dataset.
- **Exclusion:** wildfire-only, laboratory combustion, opinion pieces.

### L.2 The 27 closest studies found

Bibliographic records were checked against Crossref and OpenAlex on 2026-12-18. "Key finding" is taken from the abstract unless marked. [U] marks a detail not confirmed from the primary text. Rows 8, 9, 17, 24 and 27 have no DOI (thesis, conference paper, working paper, agency report, web page).

| # | Study | Setting / outcome | Design | Key finding | Relevance |
|---|---|---|---|---|---|
| 1 | Husile H. (2026). *Environ Res Commun* 8(3):031006. doi:10.1088/2515-7620/ae4cfa | China, 2,478 officially investigated industrial accidents, 2020–2025 | Time-stratified case-crossover, same-county controls | Daily Tmax 28–31 °C: OR 1.28 (1.05–1.57); >31 °C: OR 1.39 (1.11–1.74), against 19–25 °C. Strongest for falls from height and structural collapse, not fires | **Closest competitor** (already a self-matched design) |
| 2 | Zhu Y., Zhang H. (2026). *Risk Anal* 46(5):e70251. doi:10.1111/risa.70251 | Work-safety accidents, Chinese cities | "Environmental epidemiology approach" [U: design details] | Extreme heat: +18.7% risk. Susceptible categories: low-severity, road transport and vehicle accidents | Weaker analogue than it looks |
| 3 | Ricci F., Casson Moreno V., Cozzani V. (2020). *Chem Eng Trans* 82:79–84. doi:10.3303/CET2082014 | 305 natech events triggered by extreme temperatures (hot and cold) | Historical database | Extreme temperature is a recognised natech trigger | Mechanism, not a daily design |
| 4 | Ricci F., Casson Moreno V., Cozzani V. (2021). *Process Saf Environ Prot* 147:703–713. doi:10.1016/j.psep.2020.12.031 | 9,100 natech events | Database | Meteorological events trigger 86% [U: from an abstract summary] | Context |
| 5 | Yang D. et al. (2022). *Int J Environ Res Public Health* 19(23):15603. doi:10.3390/ijerph192315603 | 195 "large and above" hazardous chemical accidents, China 2000–2020 | Descriptive | High-temperature season has higher probability | Seasonal only |
| 6 | Wang B., Li D., Wu C. (2020). *Saf Sci* 129:104788. doi:10.1016/j.ssci.2020.104788 | Hazardous chemical accidents in the hot season, China 1989–2019 | Descriptive | [U: abstract not read] | Seasonal only; distinct from row 5 |
| 7 | Nigl T., Rübenbauer W., Pomberger R. (2019). *Detritus* 9:213–220. doi:10.31025/2611-4135/2019.13872 | 285 Austrian waste-management fires | Monitoring database from public sources | A statistical correlation with seasonal or climatic factors is shown; no direction or strength in the abstract | Same type of registry |
| 8 | Artner F. Master's thesis, Montanuniversität Leoben (supervisor R. Pomberger). No DOI | Austrian waste fires, Nov 2019–Oct 2020 | Public-source monitoring | Fires lower in colder months; no significant seasonal difference for self-ignition in waste heaps [U: from abstract snippets] | **Counter-evidence** to a pure self-heating mechanism; grey literature |
| 9 | Nigl T., Mostböck I. (2023). Conference paper, 19th Int. Symposium on Waste Management, Resource Recovery and Sustainable Landfilling. No DOI | Austrian waste fires | Database mainly from fire-department reports and media | Battery mis-throws are the main driver; counts rising | Registry analogue; not journal-reviewed |
| 10 | Juan W.-Y. et al. (2023). *Sustainability* 15(12):9756. doi:10.3390/su15129756 | 299 waste-facility fires, Kaohsiung 2017–2021 | Descriptive, monthly | Precipitation matters more than temperature (body text, Sec. 3.2; not in abstract) | **Counter-evidence** for heat |
| 11 | Fatima S.H. et al. (2021). *Environ Int* 148:106384. doi:10.1016/j.envint.2021.106384 | 22 studies meta-analysed, 6 countries, ~22M injuries | Systematic review and meta-analysis | Pooled RR 1.010 per 1 °C (1.009–1.011); varies by climate zone | Prior for effect size |
| 12 | Nath A., Sahu S., Lee J.K.W. (2026). *Curr Environ Health Rep* 13:2. doi:10.1007/s40572-025-00520-8 | 14 reviews | Umbrella review | About 1% per 1 °C, **taken from Fatima et al. 2021 (row 11)** | Not an independent second anchor for the SESOI |
| 13 | Martínez-Solanas È. et al. (2018). *Environ Health Perspect* 126(6):067002. doi:10.1289/EHP2590 | 15,992,310 injuries, Spain | DLNM, province time series | 2.72% (2.44–2.97) attributable to **all non-optimal temperatures**, moderate heat the largest part | Design template |
| 14 | Marinaccio A. et al. (2019). *Environ Int* 133:105176. doi:10.1016/j.envint.2019.105176 | 2,277,432 injuries, Italy 2006–2010 | Municipal DLNM time series with meta-analysis (not a case-crossover) | Mean temperature above the 75th percentile: RR 1.17 (1.14–1.21) | Effect-size context |
| 15 | McInnes J.A. et al. (2017). *Scand J Work Environ Health* 43(1):86–94. doi:10.5271/sjweh.3602 | Melbourne workers' compensation claims, 2002–2012 | Time-stratified case-crossover | +0.8% per °C (max) and +1% (min) in workers under 25 | Design template |
| 16 | Varghese B.M. et al. (2019). *Sci Total Environ* 687:898–906. doi:10.1016/j.scitotenv.2019.06.098 | Melbourne, Brisbane, Perth, 2005–2016 | Time-stratified case-crossover with DLNM | Extreme heat +14% in Melbourne; no overall effect in Brisbane or Perth | Pooling across climates |
| 17 | Park R.J., Pankratz N., Behrer A.P. (2021). IZA Discussion Paper 14560 (working paper) | California workers' compensation, 2001–2018 | Fixed-effects panel | Indoor manufacturing and warehousing also affected | Indoor mechanism |
| 18 | Alahmad B. et al. (2025). *Environ Health* 24:65. doi:10.1186/s12940-025-01231-1 | US, 2023 OSHA injury records (establishments with 100+ employees) | Case-crossover, matched non-injury days of the same worker | OR 1.10 at 100 °F against heat index 80 °F. [U: sample size 845,014 and matching details] | Close design; includes indoor industries |
| 19 | Hu J. et al. (2025). *Adv Clim Change Res* 16(6):1229–1238. doi:10.1016/j.accre.2025.08.007 | 243 hospitals, 11.5M injury cases (not occupational) | Hourly time-stratified case-crossover | +1.04% per 1 °C overall; peak at 03:00 | Timing |
| 20 | He C. et al. (2023). *Environ Int* 180:108231. doi:10.1016/j.envint.2023.108231 | 711,929 accidental deaths, China, Jun–Aug 2013–2019 | Individual time-stratified case-crossover | Summer heat raises accidental deaths | Design |
| 21 | Zhou L. et al. (2024). *Environ Health Perspect* 132(5):057005. doi:10.1289/EHP14057 | 988,087 injury hospitalisations, China, 2000–2019 | Time-stratified case-crossover | RR 1.18 (1.14–1.22) at the 97.5th percentile | Design |
| 22 | Williams A.A. et al. (2020). *Am J Public Health* 110(5):662–668. doi:10.2105/AJPH.2019.305563 | Boston dispatches, warm seasons Nov 2010–Apr 2014 | Relative risk and time series | Fire dispatches 10% higher on days at or above 90 °F: RR 1.10 (1.05–1.15). Outcome is all fire-department dispatches | Fire-service outcome |
| 23 | Williams A.A., McDonogh-Wong L., Spengler J.D. (2020). *GeoHealth* 4(11):e2020GH000282. doi:10.1029/2020GH000282 | Police and fire services in 23 US cities | Relative risk with time series | Fire dispatches at or above the 95th percentile of Tmax: RR +6% to +18%, nonlinear | Fire-service outcome |
| 24 | U.S. Fire Administration (2005). *The seasonal nature of fires*, FA-236. No DOI | US NFIRS fires | Descriptive | Heating fires peak in winter; **total daily fire incidence peaks in spring** | Does not by itself justify May–September |
| 25 | Eisensee T., Strömberg D. (2007). *Q J Econ* 122(2):693–728. doi:10.1162/qjec.122.2.693 | About 5,000 disasters, 1968–2002 | IV on news pressure | Other newsworthy events crowd out coverage and lower relief | Analogy for Γ < 0 (US disaster relief, not Turkish fire reporting) |
| 26 | De Ceunynck T. et al. (2015). *Accid Anal Prev* 80:142–152. doi:10.1016/j.aap.2015.04.010 | Belgian television news reporting of crashes | Selection analysis | Reporting selected by severity, time, place, road-user type and victim characteristics [U: "weekday crashes less reported"] | Media ascertainment |
| 27 | China Labour Bulletin, *Work Accident Map*. https://clb.org.hk/en/node/14930. No DOI | Media-based accident map, launched 2014 | Descriptive | Records incidents with at least 1 death or 3 affected workers; 540 incidents in 2021 against over 30,000 official accidents (about 1.8%) [U: page not read; "~1%" appears on another CLB page] | Media-registry analogue |

### L.3 Defensible novelty claim (narrowed)

> To our knowledge, based on a scoping search to be confirmed by a formal database search, no study has estimated the **short-term association between daily weather and industrial fire incidents** while **explicitly modelling registry ascertainment**. In particular:
> - none has decomposed the estimate into occurrence and recording components;
> - none has used a registry whose data-sharing channels are documented by year;
> - none has done so for Türkiye.
>
> Self-matched designs are not new here: Husile 2026 (row 1) is a case-crossover study of severe industrial accidents in China, and rows 15–21 apply the design to injuries. Novelty rests on the ascertainment model and the outcome (fires), not on the design. Two Turkish studies of industrial fires and fire-related workplace accidents exist but do not analyse weather: Topyay & Büyüker (2024), *Afet ve Risk Dergisi* 7(2):392–409, doi:10.35341/afet.1360896 (4,600 Istanbul industrial fires, 2015–2020, by cause), and Şimşek & Er (2026), *Gazi Univ J Sci* 39(3):1410–1428, doi:10.35378/gujs.1685093 (SGK fire-related workplace accidents, 2012–2022). A further case-crossover study, Kahraman (2026), *Environ Res* 308:125741, doi:10.1016/j.envres.2026.125741 (US surface-mining injuries), was seen only as a title and snippet [U].

Do **not** claim "first study of heat and industrial accidents".


### L.4 Additional references (second scoping search, 2026-12-18)

DOIs were resolved against Crossref. **OPEN** = full text read; **ABS** = abstract or record only; **REC** = bibliographic record confirmed, content not read (do not quote findings from it before reading it).

**Closest related work**
- Shi et al. (2025). Increasing fire risks in cities worldwide under warming climate. *Nature Cities* 2:254–264. doi:10.1038/s44284-025-00204-2 [REC]. Fire-service incidents against temperature in 2,847 cities; outcomes are building, outdoor and vehicle fires, not industrial fires. Numbers seen only in a press release, so verify before citing.
- Drescher K., Janzen B. (2025). When weather wounds workers: the impact of temperature on workplace accidents. *J Public Econ* 241:105258. doi:10.1016/j.jpubeco.2024.105258 [ABS]. Swiss insurance records; a prior for effect size.
- Ricci F., Casson Moreno V., Cozzani V. (2023). Natech accidents triggered by heat waves. *Safety* 9(2):33. doi:10.3390/safety9020033 [OPEN]. 204 heat-wave natechs; fire is the dominant scenario; authors note heat-wave events are under-recorded.

**Design and inference**
- Armstrong B.G., Gasparrini A., Tobias A. (2014). Conditional Poisson models: a flexible alternative to conditional logistic case cross-over analysis. *BMC Med Res Methodol* 14:122. doi:10.1186/1471-2288-14-122 [OPEN]. Basis for the equivalence checked in `prototype/`.
- Tobias A., Kim Y., Madaniyazi L. (2024). Time-stratified case-crossover studies for aggregated data in environmental epidemiology: a tutorial. *Int J Epidemiol* 53:dyae020. doi:10.1093/ije/dyae020 [ABS]; Wu Y., Li S., Guo Y. (2021). Space-time-stratified case-crossover design in environmental epidemiology study. *Health Data Sci* 2021:9870798. doi:10.34133/2021/9870798 [ABS]. Multi-location strata.
- Cameron A.C., Gelbach J.B., Miller D.L. (2008). *Rev Econ Stat* 90:414–427. doi:10.1162/rest.90.3.414 [ABS]; MacKinnon J.G., Nielsen M.O., Webb M.D. (2023). *J Econometrics* 232:272–299. doi:10.1016/j.jeconom.2022.04.001 [REC]. Clustered inference; year-month clusters have very unequal sizes, so a jackknife or wild-bootstrap sensitivity is worth pre-specifying [R].
- Kunsch H.R. (1989). *Ann Stat* 17:1217–1241. doi:10.1214/aos/1176347265 [REC]. Block bootstrap.
- Armstrong B.G., Gasparrini A., Tobias A., Sera F. (2020). Sample size issues in time series regressions of counts on environmental exposures. *BMC Med Res Methodol* 20:15. doi:10.1186/s12874-019-0894-6 [REC]. For the power study.
- Wang X., Wang S. (2020). Insight into bias in time-stratified case-crossover studies. arXiv:2001.06606 [preprint, abstract read]. Claims a weekly-trend bias; weekday strata address it by design.
- No paper directly comparing anomaly and absolute temperature exposure in a case-crossover design was found; the simulation in §E.4 is the only evidence offered.

**Ascertainment in incident registries**
- U.S. EPA (2021). *An analysis of lithium-ion battery fires in waste management and recycling*, EPA 530-R-21-002 [OPEN, grey literature]. States that relying on media reports alone underreports fires.
- van der Schaaf T., Kanse L. (2004). Biases in incident reporting databases: an empirical study in the chemical process industry. *Saf Sci* 42:57–67. doi:10.1016/s0925-7535(03)00023-7 [ABS].
- Earl J., Martin A., McCarthy J.D., Soule S.A. (2004). The use of newspaper data in the study of collective action. *Annu Rev Sociol* 30:65–80. doi:10.1146/annurev.soc.30.012703.110603 [ABS].
- Gall M., Borden K.A., Cutter S.L. (2009). When do losses count? Six fallacies of natural hazards loss data. *Bull Am Meteorol Soc* 90:799–810. doi:10.1175/2008bams2721.1 [REC].

**Exposure data**
- Muñoz-Sabater J. et al. (2021). ERA5-Land. *Earth Syst Sci Data* 13:4349–4383. doi:10.5194/essd-13-4349-2021 [REC]. Dataset citation.
- Mistry M.N. et al. (2022). Comparison of weather station and climate reanalysis data for modelling temperature-related mortality. *Sci Rep* 12:5178. doi:10.1038/s41598-022-09049-4 [ABS].
- Yılmaz M. (2022). Türkiye üzerinde ERA5 saatlik hava sıcaklığı verilerinin doğrulanması. *Doğal Afetler ve Çevre Dergisi* 8(2):207–220. doi:10.21324/dacd.1001820 [OPEN]. Validates ERA5, **not** ERA5-Land; no peer-reviewed ERA5-Land validation for Türkiye was found.

**Türkiye**
- Şimşek H., Aydoğdu M. (2020). *ISG Akademik* 2(1):35–45 [OPEN]. Descriptive use of the KMO 2019 report.
- Çataklı E., Büyükkaya E. (2022). *Mühendislikte Yakıtlar, Yangın ve Yanma Dergisi* 10(1):92–102. doi:10.52702/fce.1109352 [OPEN]. Quotes KMO 2020 counts.
- No peer-reviewed study of recycling-plant fires in Türkiye, and no OSB-fire study, was found. Counts of İSİG and press-based figures were seen only in news coverage and are [U].

**Open-science precedent and templates**
- Bispo R. et al. (2023). A decade of urban fires: Portuguese events between 2013 and 2022. *Sci Data* 10:569. doi:10.1038/s41597-023-02476-6 [ABS]. A fire data descriptor from administrative records; no data descriptor of a press-compiled industrial-accident registry was found.
- Van den Akker O.R. et al. (2021). Preregistration of secondary data analysis: a template and tutorial. *Meta-Psychology* 5. doi:10.15626/MP.2020.2625 [ABS].
- Benchimol E.I. et al. (2015). The RECORD statement. *PLoS Med* 12:e1001885. doi:10.1371/journal.pmed.1001885 [REC]; Gebru T. et al. (2021). Datasheets for datasets. *Commun ACM* 64:86–92. doi:10.1145/3458723 [REC].

---

## Changelog

- **2026-12-18 (2.1):** public draft derived from the working protocol. Source and policy links re-checked: broken Overture link replaced; ERA5-Land licence now cited to the CDS dataset page; GHSL licence evidence moved to the AWS registry; Geofabrik licence confirmed (ODbL 1.0); contributor tables 2018 and 2020–2024 added from automatic extraction (unchecked); note added that the contributor table lists thanked institutions, not record suppliers.
- **2026-12-18 (2.1):** §L.2 rewritten after a bibliographic audit: DOIs added, mirror links removed; corrected the period and design of study 1, the attributable-fraction wording of study 13, the design of study 14 and the headline result of study 22; study 12 flagged as not independent of study 11; novelty claim narrowed (§L.3).
- **2026-12-18 (2.1):** §L.4 added (second scoping search: closest related work, methods, ascertainment, exposure data, Türkiye, open-science precedent).
