# factory-planner

Predict-then-optimize production planning for small Egyptian factories: learn job times and breakdown risk from history, feed them to a constraint solver, compare against a naive Excel-style plan.

**Status: Phases 0 to 4 run on a SIMULATION only; no real factory data exists. First result is negative: see below.** See [PLAN.md](PLAN.md).

## Layout
    sim/             factory simulator (machines, jobs, shifts, breakdowns) with seeded RNG
    src/planner/     duration model, solver model (OR-Tools CP-SAT), baselines, KPIs
    scripts/         generate_data, train, plan, evaluate
    results/         tables with commit hash, labeled SIMULATION
    docs/            method, assumptions, how to plug in real logs
    tests/

## Results (SIMULATION, 30 fresh test seeds; no real factory data)
Main table: [results/eval_table_warm_SIMULATION.md](results/eval_table_warm_SIMULATION.md) (CP-SAT warm-started from EDD, 5 s, 1 core). Model metrics: [results/model_metrics_SIMULATION.json](results/model_metrics_SIMULATION.json). Total tardiness, minutes, mean over seeds:

| method | tardiness |
|---|---|
| B3 Excel-style rule | 177,828 |
| B2 FCFS dispatch | 34,182 |
| B4 CP-SAT, historical-mean durations | 10,207 |
| P CP-SAT, GBM durations (k=0.5) | 10,101 |
| B5 static EDD plan, historical means | 10,116 |
| B1 EDD dispatch (reacts to true durations) | 8,658 |
| ORACLE CP-SAT, true durations | 8,615 |

- Planning beats the Excel-style rule by a wide margin (that rule is my own documented guess, so the size of the gap says little about real Excel use).
- **The central hypothesis is not supported here:** GBM-predicted durations vs historical means gave -106 min, 95% CI [-661, +616] (no difference). GBM MAE 13.19 vs 13.29 min; q90 conformal coverage 0.904 (target 0.90). The simulator is nearly per-unit linear, so means are hard to beat.
- CP-SAT never proved optimality in 5 s; it ends at about EDD level even with true durations.
- B1 reacts to realised durations while the solver plans a fixed order, so B1 and the static plans are not equal-information; B5 is the fair static comparison.
- Earlier files `results/eval_table_SIMULATION.md` (no warm start) are kept as the first run; they used a CP-SAT without a valid hint and rounded setups, and are superseded.
- Results were produced on two different machines (the CPU model is recorded in each file); the "dirty" suffix in a recorded commit means the working tree had uncommitted changes when it ran.
- Do not read any of this as a claim about real factories.

Arabic plan report demo (SIMULATION): `python scripts/report_ar.py` -> results/report_ar_SIMULATION.md. Not done: the what-if page, WhatsApp demo, real-data import.

Reproduce: `pip install -r requirements.txt; cd scripts; python train.py; WARM=1 python evaluate.py` (resumable; set DEADLINE seconds per call; about 20 min on one core), then `python summarize.py warm_`. Tests: `pytest`. No paid services are used anywhere.
