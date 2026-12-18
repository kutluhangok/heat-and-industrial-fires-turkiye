"""Synthetic prototype for the case-crossover / conditional Poisson protocol.

NOT the real power study: weather, locations and event rates are synthetic
stand-ins chosen to resemble the KMO registry's scale (~3,400 dated events,
2017-2024). The real study must replace generate_world() with real ERA5-Land
series, real district/date structure and real daily event totals.
"""
import numpy as np
import pandas as pd

DATES = pd.date_range("2017-01-01", "2024-12-31", freq="D")
ND = len(DATES)


def generate_world(n_loc=150, seed=0):
    rng = np.random.default_rng(seed)
    doy = DATES.dayofyear.values
    seas = np.sin(2 * np.pi * (doy - 110) / 365.25)
    # common synoptic anomaly (shared across Türkiye-like domain), AR(1)
    C = np.zeros(ND)
    e = rng.normal(0, 3.0 * np.sqrt(1 - 0.8 ** 2), ND)
    for d in range(1, ND):
        C[d] = 0.8 * C[d - 1] + e[d]
    m = rng.uniform(15, 25, n_loc)
    a = rng.uniform(8, 13, n_loc)
    w = rng.uniform(0.6, 1.0, n_loc)
    E = np.zeros((n_loc, ND))
    el = rng.normal(0, 1.5 * np.sqrt(1 - 0.7 ** 2), (n_loc, ND))
    for d in range(1, ND):
        E[:, d] = 0.7 * E[:, d - 1] + el[:, d]
    T = m[:, None] + a[:, None] * seas[None, :] + w[:, None] * C[None, :] + E
    alpha = rng.normal(0, 0.8, n_loc)
    clim = m[:, None] + a[:, None] * seas[None, :]   # location day-of-year climatology
    return dict(T=T, clim=clim, alpha=alpha, n_loc=n_loc, seas=seas, rng_seed=seed)


def lagmean(T, lags):
    out = np.zeros_like(T)
    for L in lags:
        out += np.roll(T, L, axis=1)
    out /= len(lags)
    out[:, : max(lags)] = np.nan
    return out


def simulate_counts(world, beta_per5=0.0, gamma_per5=0.0, total=3400,
                    frailty_var=0.1, date_shift_p=0.0, seed=1, summer_amp=0.3,
                    expo="abs"):
    """beta_per5: true log-RR per +5 C (lag 0-1 mean) on latent incidence.
    gamma_per5: log-RR per +5 C on registry inclusion probability (ascertainment).
    date_shift_p: share of recorded events whose date is shifted +1 day (press date).
    """
    rng = np.random.default_rng(seed)
    T = world["T"]
    n_loc = world["n_loc"]
    x = lagmean(T, [0, 1]) / 5.0
    dow = DATES.dayofweek.values
    dow_eff = np.where(dow >= 5, np.log(0.7), 0.0)
    summer = summer_amp * world["seas"]
    lin = world["alpha"][:, None] + dow_eff[None, :] + summer[None, :]
    u = rng.gamma(1 / frailty_var, frailty_var, ND) if frailty_var > 0 else np.ones(ND)
    xx = np.nan_to_num(x, nan=np.nanmean(x))
    lam = np.exp(lin) * u[None, :] * np.exp((beta_per5 + gamma_per5) * (xx - np.nanmean(x)))
    lam *= total / lam.sum()
    y = rng.poisson(lam)
    if date_shift_p > 0:
        shifted = rng.binomial(y, date_shift_p)
        y = y - shifted + np.roll(shifted, 1, axis=1)
    if expo == "anom":   # fitted exposure = lag 0-1 anomaly vs local day-of-year climatology
        x = lagmean(T - world["clim"], [0, 1]) / 5.0
    return y, x


def to_panel(y, x, warm_only=False):
    n_loc, nd = y.shape
    df = pd.DataFrame({
        "loc": np.repeat(np.arange(n_loc), nd),
        "date": np.tile(DATES.values, n_loc),
        "y": y.ravel(),
        "x": x.ravel(),
    })
    df["ym"] = df["date"].dt.year.astype(str) + "-" + df["date"].dt.month.astype(str)
    df["stratum"] = (df["loc"].astype(str) + "_" + df["ym"] + "_" +
                     df["date"].dt.dayofweek.astype(str))
    df = df.dropna(subset=["x"])
    if warm_only:
        df = df[df["date"].dt.month.isin([5, 6, 7, 8, 9])]
    tot = df.groupby("stratum")["y"].transform("sum")
    df = df[tot > 0].copy()  # strata without events carry no information
    df["datestr"] = df["date"].dt.strftime("%Y-%m-%d")
    return df
