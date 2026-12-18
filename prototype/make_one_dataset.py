"""Regenerate the single synthetic dataset used for the model-equivalence check (protocol E.4.1).

Parameters reproduce the dataset behind the published numbers:
world seed 0, true RR 1.10 per +5 C on absolute lag 0-1 Tmax, all-year, 3,399 events,
3,272 informative strata, pyfixest beta = 0.169132.

Usage: python make_one_dataset.py [output.csv]
Writes columns: loc, date, y, x, ym, stratum, datestr (consumed by equiv.R).
"""
import sys
import numpy as np
from sim_core import generate_world, simulate_counts, to_panel

WORLD_SEED = 0
SIM_SEED = 1
TRUE_RR_PER5 = 1.10


def main(out="one_dataset.csv"):
    world = generate_world(seed=WORLD_SEED)
    y, x = simulate_counts(world, beta_per5=np.log(TRUE_RR_PER5), seed=SIM_SEED)
    df = to_panel(y, x, warm_only=False)
    df.to_csv(out, index=False)
    print(f"wrote {out}: events={int(df.y.sum())} strata={df.stratum.nunique()} rows={len(df)}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
