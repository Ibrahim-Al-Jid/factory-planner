"""OR-Tools CP-SAT job-shop with sequence-independent-triangle setups; objective total tardiness."""
import os
from ortools.sat.python import cp_model
import numpy as np


def _int_schedule(h, seqs, D, opid):
    n = len(D); end = np.full(n, -1, dtype=np.int64)
    ptr = [0] * len(seqs); free = [0] * len(seqs); last = [-1] * len(seqs); done = 0
    while done < n:
        moved = False
        for m, sq in enumerate(seqs):
            while ptr[m] < len(sq):
                i = sq[ptr[m]]; j, k = h.op_job[i], h.op_idx[i]
                if k > 0 and end[opid[(j, k - 1)]] < 0: break
                pe = end[opid[(j, k - 1)]] if k > 0 else 0
                p = h.job_product[j]
                su = 0 if last[m] < 0 else int(np.ceil(h.setup(m, last[m], p)))
                end[i] = max(free[m] + su, pe) + int(D[i]); free[m] = end[i]; last[m] = p
                ptr[m] += 1; done += 1; moved = True
        if not moved: raise RuntimeError("hint deadlock")
    return end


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
                su_ik = int(np.ceil(h.setup(m, h.job_product[h.op_job[i]], h.job_product[h.op_job[k]])))
                su_ki = int(np.ceil(h.setup(m, h.job_product[h.op_job[k]], h.job_product[h.op_job[i]])))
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
    last_ops = [opid[(j, len(h.ops[j]) - 1)] for j in range(h.n_jobs)]
    if warm_start:
        # hint: EDD dispatch computed on the PLANNED durations (never on true ones)
        from sim.factory_sim import dispatch, execute_sequences
        hs = dispatch(h, "EDD", durations=D.astype(float))
        hend = _int_schedule(h, hs, D, opid)  # integer forward pass with the solver's ceil'd setups
        pos = {i: (m, k) for m, sq in enumerate(hs) for k, i in enumerate(sq)}
        for i in range(n):
            si = int(hend[i] - D[i])
            md.AddHint(s[i], si); md.AddHint(e[i], si + int(D[i]))
        for j in range(h.n_jobs):
            li = last_ops[j]; md.AddHint(tard[j], max(0, int(hend[li]) - int(round(h.due[j]))))
        for (i, k), x in order.items():
            md.AddHint(x, 1 if pos[i][1] < pos[k][1] else 0)
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_workers = workers
    sv.parameters.repair_hint = True
    sv.parameters.random_seed = seed
    if os.environ.get("CPLOG"): sv.parameters.log_search_progress = True
    st = sv.Solve(md)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"no solution: {sv.StatusName(st)}")
    seqs = [sorted(lst, key=lambda i: sv.Value(s[i])) for lst in by_m]
    return seqs, sv.StatusName(st), sv.WallTime()
