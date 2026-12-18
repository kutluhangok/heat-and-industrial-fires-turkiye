import json, sys
import numpy as np
import pandas as pd

TRUE = {"A_null_allyear": 0.0, "B_rr102_warm": np.log(1.02), "C_rr105_warm": np.log(1.05),
        "D_rr110_warm": np.log(1.10), "E_rr110_warm_shift30": np.log(1.10),
        "F_null_ascert110_warm": 0.0, "G_null_allyear_noseason": 0.0, "H_null_warm_anom": 0.0,
        "I_rr105_warm_anom": np.log(1.05), "J_rr110_warm_anom": np.log(1.10),
        "K_null_warm_anom_frail03": 0.0}
rows = []
for fn in sys.argv[1:]:
    with open(fn) as fh:
        rows += [json.loads(l) for l in fh if l.strip()]
df = pd.DataFrame(rows)
out = []
for scen, g in df.groupby("scen"):
    b0 = TRUE[scen]
    r = {"scenario": scen, "reps": len(g), "true_RR": round(np.exp(b0), 3),
         "mean_events": int(g.n_events.mean()),
         "mean_RR_hat": round(float(np.exp(g.b.mean())), 4),
         "bias_logRR": round(float(g.b.mean() - b0), 4),
         "emp_SD": round(float(g.b.std(ddof=1)), 4)}
    for se in ["iid", "iid_k0", "CR_ym", "CR_date", "CR_ym_loc"]:
        if "se_" + se not in g or g["se_" + se].isna().all():
            continue
        s = g["se_" + se]
        cover = np.mean(np.abs(g.b - b0) <= 1.96 * s)
        reject0 = np.mean(np.abs(g.b) > 1.96 * s)
        r[f"meanSE_{se}"] = round(float(s.mean()), 4)
        r[f"cover_{se}"] = round(float(cover), 3)
        r[f"rej0_{se}"] = round(float(reject0), 3)
    out.append(r)
res = pd.DataFrame(out).set_index("scenario").T
print(res.to_string())
