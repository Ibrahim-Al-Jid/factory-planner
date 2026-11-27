"""Baselines.  B1/B2 dispatch dynamically; B3 is the documented 'Excel-style' manual rule;
B4 is CP-SAT with historical mean durations per (machine, product) per unit."""
import numpy as np
from sim.factory_sim import dispatch, execute_sequences
from .solver import solve


def excel_style(h, std_per_unit):
    """Planner sorts jobs by due date, schedules each job fully (all ops back to back) at the earliest
    slot using a 'standard time' table (minutes/unit by machine and product, no setups, no risk
    buffer), then the shop floor follows that machine order."""
    M = h.factory.n_machines
    free = np.zeros(M)
    opid = {(h.op_job[i], h.op_idx[i]): i for i in range(len(h.op_job))}
    seqs = [[] for _ in range(M)]
    for j in np.argsort(h.due, kind="stable"):
        t = 0.0
        for k, m in enumerate(h.ops[j]):
            i = opid[(j, k)]
            d = std_per_unit[m, h.job_product[j]] * h.job_qty[j]
            st = max(t, free[m]); t = free[m] = st + d
            seqs[m].append(i)
    return seqs


def historical_mean_per_unit(train_feats, train_dur, n_machines, n_products):
    """Mean realised minutes per unit by (machine, product) on training history."""
    s = np.zeros((n_machines, n_products)); c = np.zeros((n_machines, n_products))
    m = train_feats[:, 0].astype(int); p = train_feats[:, 1].astype(int)
    np.add.at(s, (m, p), train_dur / train_feats[:, 2]); np.add.at(c, (m, p), 1)
    return s / np.maximum(c, 1)
