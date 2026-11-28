# Results (SIMULATION, not real factory data)

Commit: `79774b13e501ae1b348c6ad095e9bc580564caa1+dirty`. Hardware: AMD EPYC 9655 96-Core Processor; 1 logical CPU(s) visible; CP-SAT workers=1. CP-SAT time limit 5.0 s per solve, warm start from EDD-on-planned-durations: True.
Seeds: 30 fresh test horizons. Risk-buffer k chosen on validation horizons: k=0.5 (validation tardiness {'0.0': 12139.55768011631, '0.5': 11984.662671500082, '1.0': 12010.154022583773}).

| method | late jobs % (mean ± sd) | total tardiness min (mean ± sd) | makespan min | utilisation % |
|---|---|---|---|---|
| B1_EDD | 23.8 ± 9.3 | 8658 ± 4096 | 4700 ± 681 | 46.3 ± 5.6 |
| B2_FCFS | 45.4 ± 8.4 | 34182 ± 7535 | 4503 ± 686 | 48.4 ± 6.0 |
| B3_excel_style | 78.2 ± 5.5 | 177828 ± 33463 | 9590 ± 969 | 22.5 ± 1.6 |
| B4_cpsat_hist_mean | 25.8 ± 9.0 | 10207 ± 4631 | 4765 ± 663 | 45.6 ± 5.1 |
| B5_static_EDD_hist_mean | 25.8 ± 9.0 | 10116 ± 4585 | 4763 ± 669 | 45.7 ± 5.2 |
| P_cpsat_gbm_k0.5 | 26.4 ± 10.2 | 10101 ± 4534 | 4761 ± 702 | 45.8 ± 5.4 |
| ORACLE_cpsat_true_durations | 23.8 ± 9.4 | 8615 ± 4086 | 4699 ± 679 | 46.3 ± 5.5 |

Paired difference in total tardiness (first minus second; negative = first is better), mean and 95% bootstrap CI over seeds:

- P_cpsat_gbm_k0.5 vs B4_cpsat_hist_mean: -106 min [-661, +616]
- P_cpsat_gbm_k0.5 vs B3_excel_style: -167727 min [-179132, -156382]
- B4_cpsat_hist_mean vs B3_excel_style: -167621 min [-178900, -156413]
- P_cpsat_gbm_k0.5 vs B1_EDD: +1443 min [+697, +2335]
- P_cpsat_gbm_k0.5 vs B5_static_EDD_hist_mean: -15 min [-551, +682]
- B4_cpsat_hist_mean vs B5_static_EDD_hist_mean: +91 min [-49, +337]

Solver status counts: FEASIBLE=90
Median solve wall time 5.0 s, max 5.0 s.
