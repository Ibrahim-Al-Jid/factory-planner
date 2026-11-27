# Simulator assumptions (SIMULATION, all of it)

Everything below is a modelling choice by the repo author, not a measurement of any real factory.

- One factory (seed 1234), 8 machines, 5 products. Jobs have 2 to 4 operations on distinct machines in random routing order; 80 jobs per horizon, all released at time 0.
- Time is in working minutes; shift calendars are abstracted away (the clock only runs during staffed time). PLAN Phase 0 called for shifts: modelled only as a per-job crew factor (3 crews, speed 0.95/1.00/1.12), not as a calendar.
- True operation time = base[machine, product] x quantity x crew factor x lognormal(0, 0.15) noise, plus a breakdown delay (lognormal, median 90 min) with probability 1 - exp(-rate x hours), rate rising with machine age and hours since maintenance at horizon start.
- Setup: 25 min x machine factor when the product changes on a machine, else 0. The planner is assumed to know this matrix exactly. Real shops will not.
- Due dates: uniform fraction (0.25 to 1.0) of the busiest machine's nominal work, plus the job's own work content. Tight by construction (many jobs are late for every method); this is a stress setting, not calibrated to any real shop.
- Execution: a plan fixes the job order per machine; the simulator then runs that order against the true durations.
- Splits (disjoint seeds): train 60 horizons, calibration 20, validation 12 (chooses the risk buffer k), test 30.

## Limits
- The GBM learns functions the simulator itself defines. Gains or losses here say nothing about real factories until Phase 6 uses real logs.
- Breakdown delay depends only on features known at planning time, which makes it more predictable than real breakdowns.
