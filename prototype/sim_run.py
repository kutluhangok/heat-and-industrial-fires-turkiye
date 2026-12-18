import sys, json, warnings
import numpy as np
import pyfixest as pf
from multiprocessing import Pool
from sim_core import generate_world, simulate_counts, to_panel

warnings.filterwarnings("ignore")
WORLD = generate_world(seed=0)  # fixed "real" weather series, as in the protocol
VCOVS = {"iid": "iid", "iid_k0": "iid_k0", "CR_ym": {"CRV1": "ym"}, "CR_date": {"CRV1": "datestr"},
         "CR_ym_loc": {"CRV1": "ym+loc"}}

SCEN = {
    "A_null_allyear":      dict(beta=0.0, gamma=0.0, shift=0.0, warm=False),
    "B_rr102_warm":        dict(beta=np.log(1.02), gamma=0.0, shift=0.0, warm=True),
    "C_rr105_warm":        dict(beta=np.log(1.05), gamma=0.0, shift=0.0, warm=True),
    "D_rr110_warm":        dict(beta=np.log(1.10), gamma=0.0, shift=0.0, warm=True),
    "E_rr110_warm_shift30": dict(beta=np.log(1.10), gamma=0.0, shift=0.30, warm=True),
    "F_null_ascert110_warm": dict(beta=0.0, gamma=np.log(1.10), shift=0.0, warm=True),
    "G_null_allyear_noseason": dict(beta=0.0, gamma=0.0, shift=0.0, warm=False, summer=0.0),
    "H_null_warm_anom": dict(beta=0.0, gamma=0.0, shift=0.0, warm=True, expo="anom"),
    "I_rr105_warm_anom": dict(beta=np.log(1.05), gamma=0.0, shift=0.0, warm=True, expo="anom"),
    "J_rr110_warm_anom": dict(beta=np.log(1.10), gamma=0.0, shift=0.0, warm=True, expo="anom"),
    "K_null_warm_anom_frail03": dict(beta=0.0, gamma=0.0, shift=0.0, warm=True, expo="anom", frail=0.3),
}


def one(args):
    name, rep = args
    s = SCEN[name]
    y, x = simulate_counts(WORLD, beta_per5=s["beta"], gamma_per5=s["gamma"],
                           date_shift_p=s["shift"], seed=10_000 + rep,
                           summer_amp=s.get("summer", 0.3), expo=s.get("expo", "abs"),
                           frailty_var=s.get("frail", 0.1))
    df = to_panel(y, x, warm_only=s["warm"])
    f = pf.fepois("y ~ x | stratum", data=df, vcov="iid")
    out = {"scen": name, "rep": rep, "b": float(f.coef()["x"]),
           "n_events": int(df["y"].sum())}
    for k, v in VCOVS.items():
        if v == "iid_k0":
            g = pf.fepois("y ~ x | stratum", data=df, vcov="iid", ssc=pf.ssc(k_fixef="none"))
            out["se_" + k] = float(g.se()["x"])
        else:
            out["se_" + k] = float(f.vcov(v).se()["x"])
    return out


if __name__ == "__main__":
    reps = int(sys.argv[1])
    names = sys.argv[2].split(",")
    jobs = [(n, r) for n in names for r in range(reps)]
    with Pool(2) as p, open(sys.argv[3], "a") as fh:
        for res in p.imap_unordered(one, jobs, chunksize=4):
            fh.write(json.dumps(res) + "\n")
            fh.flush()
