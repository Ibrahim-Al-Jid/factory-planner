import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(__file__), ".."), os.path.join(os.path.dirname(__file__), "..", "src")]
import numpy as np
from sim.factory_sim import make_factory, make_horizon, dispatch, execute_sequences
from planner.solver import solve
from planner.kpi import kpis

def H(seed=1, n=12): return make_horizon(make_factory(7, 4), seed, n)

def test_seeded_determinism():
    a, b = H(), H()
    assert np.array_equal(a.true_dur, b.true_dur) and np.array_equal(a.due, b.due)

def test_dispatch_respects_precedence_and_machines():
    h = H()
    for rule in ("EDD", "FCFS"):
        seqs = dispatch(h, rule)
        assert sorted(i for s in seqs for i in s) == list(range(len(h.true_dur)))
        comp, end = execute_sequences(h, seqs)
        for j in range(h.n_jobs):
            ends = [end[i] for i in np.where(h.op_job == j)[0]]
            assert ends == sorted(ends)

def test_solver_feasible_and_not_worse_than_fcfs_on_known_durations():
    h = H()
    seqs, st, _ = solve(h, h.true_dur, time_limit=5)
    comp, end = execute_sequences(h, seqs)
    assert kpis(h, comp, end)["total_tardiness"] <= kpis(h, *execute_sequences(h, dispatch(h, "FCFS")))["total_tardiness"] + 1e-6

def test_kpis_labels():
    h = H(); comp, end = execute_sequences(h, dispatch(h, "EDD"))
    k = kpis(h, comp, end); assert 0 <= k["utilisation_pct"] <= 100 and k["makespan"] > 0

def test_warm_start_not_worse_than_edd_on_planned_durations():
    h = H(3, 15)
    d = h.true_dur
    seqs, st, _ = solve(h, d, time_limit=5, warm_start=True)
    e1 = kpis(h, *execute_sequences(h, seqs))["total_tardiness"]
    e0 = kpis(h, *execute_sequences(h, dispatch(h, "EDD")))["total_tardiness"]
    assert e1 <= e0 + 1e-6
