"""Python-side model-equivalence check (protocol E.4.1), plus a package-free cross-check.

1. pyfixest fepois with default and k_fixef="none" small-sample settings, iid and CRV1 by year-month.
2. Independent Newton-Raphson on the conditional (multinomial) likelihood, no modelling package.
   Conditioning a Poisson model on stratum totals gives a multinomial over the days of each stratum,
   so its coefficient must equal the pyfixest/gnm coefficient.

R-side checks (gnm, clogit, vcovCL) live in equiv.R and need R with gnm, survival, sandwich.

Usage: python check_equivalence.py one_dataset.csv
"""
import sys
import warnings
import numpy as np
import pandas as pd
import pyfixest as pf

warnings.filterwarnings("ignore")


def conditional_poisson(df, tol=1e-12):
    """Newton-Raphson for beta in a stratified multinomial logit with one covariate."""
    g = df.groupby("stratum", sort=False)
    beta = 0.0
    for _ in range(50):
        score = 0.0
        info = 0.0
        for _, d in g:
            y = d["y"].to_numpy()
            x = d["x"].to_numpy()
            w = np.exp(beta * x)
            p = w / w.sum()
            n = y.sum()
            xbar = (p * x).sum()
            score += (y * x).sum() - n * xbar
            info += n * ((p * x * x).sum() - xbar ** 2)
        step = score / info
        beta += step
        if abs(step) < tol:
            break
    return beta, 1.0 / np.sqrt(info)


def main(path):
    df = pd.read_csv(path)
    f = pf.fepois("y ~ x | stratum", data=df, vcov="iid")
    out = {
        "pyfixest iid, default ssc": (f.coef()["x"], f.se()["x"]),
    }
    g = pf.fepois("y ~ x | stratum", data=df, vcov="iid", ssc=pf.ssc(k_fixef="none"))
    out["pyfixest iid, ssc(k_fixef='none')"] = (g.coef()["x"], g.se()["x"])
    for label, kw in [("default ssc", {}), ("ssc(k_fixef='none')", {"ssc": pf.ssc(k_fixef="none")})]:
        h = pf.fepois("y ~ x | stratum", data=df, vcov={"CRV1": "ym"}, **kw)
        out[f"pyfixest CRV1 year-month, {label}"] = (h.coef()["x"], h.se()["x"])
    b, se = conditional_poisson(df)
    out["package-free conditional likelihood"] = (b, se)

    lines = [f"events={int(df.y.sum())} informative_strata={df.stratum.nunique()}"]
    for k, (b_, s_) in out.items():
        lines.append(f"{k:<45s} b={b_:.6f} se={s_:.6f}")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
