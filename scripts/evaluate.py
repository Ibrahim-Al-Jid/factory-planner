"""Phases 2+4: compare planners on fresh SIMULATED test horizons (30 seeds).  Slow (~15 min, 1 core)."""
import json, sys, time
from common import *
from planner.models import DurationModel
from planner.baselines import excel_style, historical_mean_per_unit
from planner.solver import solve
from planner.kpi import kpis
from sim.factory_sim import dispatch, execute_sequences

TL = float(os.environ.get("SOLVE_SECONDS", 5))
f, tr = horizons("train"); _, ca = horizons("calib"); _, va = horizons("val"); _, te = horizons("test")
X, y = stack(tr); Xc, yc = stack(ca)
mdl = DurationModel().fit(X, y, Xc, yc)
hm = historical_mean_per_unit(X, y, f.n_machines, 5)
hist = lambda h: hm[h.op_mach, h.job_product[h.op_job]] * h.job_qty[h.op_job]

def run(h, name, ks=None):
    t0 = time.time(); meta = {}
    if name == "B1_EDD": seqs = dispatch(h, "EDD")
    elif name == "B2_FCFS": seqs = dispatch(h, "FCFS")
    elif name == "B3_excel_style": seqs = excel_style(h, hm)
    else:
        if name == "B4_cpsat_hist_mean": p = hist(h)
        elif name.startswith("P_cpsat_gbm_k"): p = mdl.planned(h.op_feat, float(name.split("_k")[1]))
        elif name == "ORACLE_cpsat_true_durations": p = h.true_dur
        seqs, st, w = solve(h, p, TL); meta = {"status": st, "solve_s": w}
    comp, end = execute_sequences(h, seqs)
    r = kpis(h, comp, end); r.update(meta); r["plan_wall_s"] = time.time() - t0
    return r

# choose risk-buffer k on VALIDATION horizons only (never on test)
KS = [0.0, 0.5, 1.0]
val = {k: np.mean([run(h, f"P_cpsat_gbm_k{k}")["total_tardiness"] for h in va]) for k in KS}
kbest = min(val, key=val.get); print("val tardiness by k", val, "-> k =", kbest, flush=True)
methods = ["B1_EDD", "B2_FCFS", "B3_excel_style", "B4_cpsat_hist_mean", f"P_cpsat_gbm_k{kbest}", "ORACLE_cpsat_true_durations"]
rows = []
for s, h in zip(SPLITS["test"], te):
    for m in methods:
        r = run(h, m); r.update(seed=s, method=m); rows.append(r)
    print("seed", s, "done", flush=True)
    json.dump({"label": "SIMULATION", "commit": commit(), "hardware": hardware(), "solve_time_limit_s": TL, "k_val": val,
               "k_chosen": kbest, "rows": rows}, open("results/eval_raw_SIMULATION.json", "w"), indent=1)
