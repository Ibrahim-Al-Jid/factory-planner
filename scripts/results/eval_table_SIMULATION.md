# Results (SIMULATION, not real factory data)

Commit: `190768b25c8cce063a7db42287f5875b563f0fd9+dirty`. Hardware: Intel(R) Xeon(R) Platinum 8375C CPU @ 2.90GHz; 1 logical CPU(s) visible; CP-SAT workers=1. CP-SAT time limit 5.0 s per solve.
Seeds: 30 fresh test horizons. Risk-buffer k chosen on validation horizons: k=0.5 (validation tardiness {'0.0': 53839.75939524134, '0.5': 45906.43568403096, '1.0': 49703.91190682421}).

| method | late jobs % (mean ± sd) | total tardiness min (mean ± sd) | makespan min | utilisation % |
|---|---|---|---|---|
| B1_EDD | 23.8 ± 9.3 | 8658 ± 4096 | 4700 ± 681 | 46.3 ± 5.6 |
| B2_FCFS | 45.4 ± 8.4 | 34182 ± 7535 | 4503 ± 686 | 48.4 ± 6.0 |
| B3_excel_style | 78.2 ± 5.5 | 177828 ± 33463 | 9590 ± 969 | 22.5 ± 1.6 |
| B4_cpsat_hist_mean | 50.1 ± 9.5 | 44779 ± 17485 | 4993 ± 614 | 43.4 ± 4.7 |
| P_cpsat_gbm_k0.5 | 45.1 ± 10.1 | 44600 ± 18968 | 5082 ± 731 | 42.8 ± 4.7 |
| ORACLE_cpsat_true_durations | 39.5 ± 8.6 | 36567 ± 14111 | 4856 ± 735 | 44.9 ± 5.6 |

Paired difference in total tardiness (first minus second; negative = first is better), mean and 95% bootstrap CI over seeds:

- P_cpsat_gbm_k0.5 vs B4_cpsat_hist_mean: -180 min [-7277, +7154]
- P_cpsat_gbm_k0.5 vs B3_excel_style: -133228 min [-145677, -121138]
- B4_cpsat_hist_mean vs B3_excel_style: -133048 min [-146316, -120311]
- P_cpsat_gbm_k0.5 vs B1_EDD: +35942 min [+30139, +42203]

Solver status counts: FEASIBLE=90
Median solve wall time 5.0 s, max 5.0 s.
