# Results (SIMULATION, not real factory data)

Commit: `acf4e6e795a4e18fd7d4869bff57719ca2ab2fb2+dirty`. Hardware: AMD EPYC 9655 96-Core Processor; 1 logical CPU(s) visible; CP-SAT workers=1. CP-SAT time limit 5.0 s per solve, warm start from EDD-on-planned-durations: True.
Seeds: 30 fresh test horizons. Risk-buffer k chosen on validation horizons: k=0.0 (validation tardiness {'0.0': 14838.372172867334, '0.5': 17229.57508951049, '1.0': 15113.580223445475}).

| method | late jobs % (mean ± sd) | total tardiness min (mean ± sd) | makespan min | utilisation % |
|---|---|---|---|---|
| B1_EDD | 23.8 ± 9.3 | 8658 ± 4096 | 4700 ± 681 | 46.3 ± 5.6 |
| B2_FCFS | 45.4 ± 8.4 | 34182 ± 7535 | 4503 ± 686 | 48.4 ± 6.0 |
| B3_excel_style | 78.2 ± 5.5 | 177828 ± 33463 | 9590 ± 969 | 22.5 ± 1.6 |
| B4_cpsat_hist_mean | 30.5 ± 10.9 | 14832 ± 6536 | 4739 ± 634 | 45.8 ± 4.8 |
| B5_static_EDD_hist_mean | 25.8 ± 9.0 | 10116 ± 4585 | 4763 ± 669 | 45.7 ± 5.2 |
| P_cpsat_gbm_k0.0 | 31.6 ± 9.6 | 16477 ± 7917 | 4739 ± 660 | 45.8 ± 4.9 |
| ORACLE_cpsat_true_durations | 26.3 ± 9.2 | 13613 ± 5933 | 4686 ± 672 | 46.4 ± 5.3 |

Paired difference in total tardiness (first minus second; negative = first is better), mean and 95% bootstrap CI over seeds:

- P_cpsat_gbm_k0.0 vs B4_cpsat_hist_mean: +1645 min [-1844, +5646]
- P_cpsat_gbm_k0.0 vs B3_excel_style: -161351 min [-173469, -149068]
- B4_cpsat_hist_mean vs B3_excel_style: -162996 min [-174657, -151088]
- P_cpsat_gbm_k0.0 vs B1_EDD: +7819 min [+5213, +11250]
- P_cpsat_gbm_k0.0 vs B5_static_EDD_hist_mean: +6361 min [+3874, +9896]
- B4_cpsat_hist_mean vs B5_static_EDD_hist_mean: +4716 min [+3071, +6928]

Solver status counts: FEASIBLE=90
Median solve wall time 5.0 s, max 5.0 s.
