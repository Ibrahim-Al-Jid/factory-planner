# factory-planner

Predict-then-optimize production planning for small Egyptian factories: learn job times and breakdown risk from history, feed them to a constraint solver, compare against a naive Excel-style plan.

**Status: planning. No results yet. Version 1 will run on a SIMULATION only; no real factory data exists yet.** See [PLAN.md](PLAN.md).

## Layout
    sim/             factory simulator (machines, jobs, shifts, breakdowns) with seeded RNG
    src/planner/     duration model, solver model (OR-Tools CP-SAT), baselines, KPIs
    scripts/         generate_data, train, plan, evaluate
    results/         tables with commit hash, labeled SIMULATION
    docs/            method, assumptions, how to plug in real logs
    tests/
