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

## First results (SIMULATION, 30 test seeds, commit in results files)
Full table: [results/eval_table_SIMULATION.md](results/eval_table_SIMULATION.md). Model metrics: [results/model_metrics_SIMULATION.json](results/model_metrics_SIMULATION.json).

- The gradient-boosting model barely beats a per-unit historical mean: MAE 13.19 vs 13.29 min on held-out SIMULATION operations. q90 coverage after conformal correction: 0.904 (target 0.90).
- Solver with predicted durations vs solver with historical means: no measurable difference in tardiness (paired mean -180 min, 95% CI [-7277, +7154]).
- Both CP-SAT variants beat the Excel-style rule by a wide margin (about 133,000 min of tardiness) but lose to plain earliest-due-date dispatch (EDD 8,658 vs 44,600 mean tardiness). CP-SAT at 5 s and 1 worker only found feasible, not optimal, solutions; even with true durations it does worse than EDD. So in this setup the solver, not the duration prediction, is the bottleneck.
- Do not read any of this as a claim about real factories.

Reproduce: `pip install -r requirements.txt; cd scripts; python train.py; python evaluate.py` (resumable, set DEADLINE seconds per call; about 15 min on one core) then `python summarize.py`. Tests: `pytest`.
