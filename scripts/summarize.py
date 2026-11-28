"""Build the results table (mean, std, paired bootstrap CI vs B3 and B4) from eval_raw_SIMULATION.json."""
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, sys, numpy as np
TAG = sys.argv[1] if len(sys.argv) > 1 else ""
d = json.load(open(f"results/eval_raw_{TAG}SIMULATION.json")); rows = d["rows"]
meths = list(dict.fromkeys(r["method"] for r in rows)); seeds = sorted({r["seed"] for r in rows})
def col(m, key): return np.array([next(r[key] for r in rows if r["method"] == m and r["seed"] == s) for s in seeds])
rng = np.random.default_rng(0)
def ci(a, b):
    diff = a - b; bs = [rng.choice(diff, len(diff)).mean() for _ in range(5000)]
    return diff.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
pm = [m for m in meths if m.startswith("P_")][0]
L = [f"# Results (SIMULATION, not real factory data)\n", f"Commit: `{d['commit']}`. Hardware: {d['hardware']}. CP-SAT time limit {d['solve_time_limit_s']} s per solve, warm start from EDD-on-planned-durations: {d.get('warm_start', False)}.",
     f"Seeds: {len(seeds)} fresh test horizons. Risk-buffer k chosen on validation horizons: k={d['k_chosen']} (validation tardiness {d['k_val']}).\n",
     "| method | late jobs % (mean ± sd) | total tardiness min (mean ± sd) | makespan min | utilisation % |", "|---|---|---|---|---|"]
for m in meths:
    c = lambda k: (col(m, k).mean(), col(m, k).std(ddof=1))
    L.append(f"| {m} | {c('late_pct')[0]:.1f} ± {c('late_pct')[1]:.1f} | {c('total_tardiness')[0]:.0f} ± {c('total_tardiness')[1]:.0f} | {c('makespan')[0]:.0f} ± {c('makespan')[1]:.0f} | {c('utilisation_pct')[0]:.1f} ± {c('utilisation_pct')[1]:.1f} |")
L += ["", "Paired difference in total tardiness (first minus second; negative = first is better), mean and 95% bootstrap CI over seeds:", ""]
for a, b in [(pm, "B4_cpsat_hist_mean"), (pm, "B3_excel_style"), ("B4_cpsat_hist_mean", "B3_excel_style"), (pm, "B1_EDD"), (pm, "B5_static_EDD_hist_mean"), ("B4_cpsat_hist_mean", "B5_static_EDD_hist_mean")]:
    mu, lo, hi = ci(col(a, "total_tardiness"), col(b, "total_tardiness"))
    L.append(f"- {a} vs {b}: {mu:+.0f} min [{lo:+.0f}, {hi:+.0f}]")
st = [r for r in rows if "status" in r]
L += ["", "Solver status counts: " + ", ".join(f"{s}={sum(1 for r in st if r['status']==s)}" for s in sorted({r['status'] for r in st})),
      f"Median solve wall time {np.median([r['solve_s'] for r in st]):.1f} s, max {max(r['solve_s'] for r in st):.1f} s."]
open(f"results/eval_table_{TAG}SIMULATION.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
