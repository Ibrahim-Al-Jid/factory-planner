"""OR-Tools CP-SAT job-shop with sequence-independent-triangle setups; objective total tardiness."""
from ortools.sat.python import cp_model
import numpy as np


def solve(h, planned, time_limit=5.0, seed=0, workers=1, warm_start=True):
    """planned: [n_ops] planned durations (minutes).  Returns (per-machine sequences, status, wall_s)."""
    D = np.maximum(1, np.round(planned)).astype(int)
    n = len(D)
    M = h.factory.n_machines
    hor = int(D.sum() + 40 * M * 30) + 1
    md = cp_model.CpModel()
    s = [md.NewIntVar(0, hor, f"s{i}") for i in range(n)]
    e = [md.NewIntVar(0, hor, f"e{i}") for i in range(n)]
    for i in range(n):
        md.Add(e[i] == s[i] + int(D[i]))
    opid = {(h.op_job[i], h.op_idx[i]): i for i in range(n)}
    for j in range(h.n_jobs):
        for k in range(1, len(h.ops[j])):
            md.Add(s[opid[(j, k)]] >= e[opid[(j, k - 1)]])
    by_m = [[] for _ in range(M)]
    for i in range(n):
        by_m[h.op_mach[i]].append(i)
    order = {}
    for m, lst in enumerate(by_m):
        for a in range(len(lst)):
            for b in range(a + 1, len(lst)):
                i, k = lst[a], lst[b]
                su_ik = int(round(h.setup(m, h.job_product[h.op_job[i]], h.job_product[h.op_job[k]])))
                su_ki = int(round(h.setup(m, h.job_product[h.op_job[k]], h.job_product[h.op_job[i]])))
                x = md.NewBoolVar(f"o{i}_{k}")
                md.Add(s[k] >= e[i] + su_ik).OnlyEnforceIf(x)
                md.Add(s[i] >= e[k] + su_ki).OnlyEnforceIf(x.Not())
                order[(i, k)] = x
    tard = []
    for j in range(h.n_jobs):
        last = opid[(j, len(h.ops[j]) - 1)]
        t = md.NewIntVar(0, hor, f"t{j}")
        md.Add(t >= e[last] - int(round(h.due[j])))
        tard.append(t)
    md.Minimize(sum(tard))
    if warm_start:
        # hint: EDD dispatch computed on the PLANNED durations (never on true ones)
        from sim.factory_sim import dispatch, execute_sequences
        hs = dispatch(h, "EDD", durations=D.astype(float))
        _, hend = execute_sequences(h, hs, durations=D.astype(float))
        pos = {i: (m, k) for m, sq in enumerate(hs) for k, i in enumerate(sq)}
        for i in range(n):
            md.AddHint(s[i], int(round(hend[i] - D[i])))
        for (i, k), x in order.items():
            md.AddHint(x, 1 if pos[i][1] < pos[k][1] else 0)
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_workers = workers
    sv.parameters.random_seed = seed
    st = sv.Solve(md)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"no solution: {sv.StatusName(st)}")
    seqs = [sorted(lst, key=lambda i: sv.Value(s[i])) for lst in by_m]
    return seqs, sv.StatusName(st), sv.WallTime()
