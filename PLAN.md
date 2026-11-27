# PLAN: factory-planner

Status legend: TODO / DOING / DONE. Phases 0 to 4 have first results (SIMULATION); see results/.

## Problem
Small factories plan in Excel and in one planner's head. Late orders and idle machines follow. Large vendors target big enterprises; the small-factory end is open (see earlier market research; not re-verified here).

## Approach
Predict job processing time and breakdown risk with gradient boosting (with quantile or conformal uncertainty), then solve the schedule with OR-Tools CP-SAT using risk-adjusted durations. Compare to baselines.

## Phase 0: Scope [DONE, docs/assumptions.md; shifts reduced to a crew factor]
- One job-shop with 5 to 15 machines, 50 to 200 jobs per horizon, shifts, setup times, due dates.
- Decide the KPI set: late orders, total tardiness, makespan, machine utilisation.

## Phase 1: Simulator (SIMULATION) [DONE]
- Seeded generator with documented assumptions: duration distributions per machine and product, breakdown process, setup matrix.
- All results from it are labeled SIMULATION. No claim about real factories.

## Phase 2: Baselines [DONE]
- B1: earliest due date, B2: first come first served, B3: "Excel-style" manual rule (documented), B4: solver with mean durations.

## Phase 3: Duration and risk model [DONE, weak gain over historical means, see results]
- Gradient boosting on simulated history; report MAE and interval coverage on held-out seeds.

## Phase 4: Predict-then-optimize [DOING: first run done, hypothesis NOT supported; solver is the bottleneck]
- Solver with predicted durations plus risk buffer; evaluate on fresh simulated runs against ground-truth durations.
- Report mean and spread over at least 30 seeds; paired comparison with baselines.

## Phase 5: Interface [TODO]
- Arabic report and a simple what-if page (can I promise this due date?). WhatsApp demo only after the core results exist.

## Phase 6: Real-data bridge [TODO, needs a pilot factory]
- Import spec for a real factory's logs. No claims until real data is used. This phase needs the owner to find a pilot.

## Definition of done (v1)
SIMULATION results table across seeds, tests, docs that state assumptions and limits plainly.

## Risks
- Simulated gains may not transfer: say so in README.
- Solver time on larger instances: report runtimes with hardware.

## Working rules
- Measured numbers only. Every number in this repo comes from a script in `src/` or `scripts/` and is stored under `results/` with the commit hash that produced it. Nothing is estimated or invented.
- Anything run on simulated or synthetic data is labeled "SIMULATION" or "SYNTHETIC" wherever it appears (tables, plots, README).
- Each phase ends with a docs update: PLAN status, CHANGELOG line, README steps checked against a clean checkout.
- No secrets, no raw personal data, no third-party data committed unless its licence is recorded in `DATA_LICENSES.md`.

## Next (from first results)
- CP-SAT (5 s, 1 worker) never proved optimality and loses to plain EDD even with true durations. Try: warm start from the EDD schedule, longer limits, a tardiness-aware dispatch rule with predicted durations, then re-test whether better durations help.
- Make the simulator less dominated by a multiplicative structure so the GBM has something to learn beyond per-unit means (only if that is a defensible reading of real shops; otherwise wait for real logs).
