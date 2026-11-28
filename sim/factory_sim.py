"""SIMULATION: seeded job-shop generator and executor.  Nothing here is real factory data.

Time unit: working minutes (shift calendar is abstracted: the clock only runs
during staffed time; see docs/assumptions.md).
"""
from dataclasses import dataclass
import numpy as np

N_PRODUCTS = 5
CREWS = 3
CREW_SPEED = np.array([0.95, 1.0, 1.12])      # crew factor on duration
CHANGEOVER = 25.0                              # minutes when product changes on a machine


@dataclass(frozen=True)
class Factory:
    """Fixed per-factory parameters (drawn once from a factory seed)."""
    n_machines: int
    base: np.ndarray        # [machine, product] minutes per unit
    age: np.ndarray         # machine age in years
    setup_scale: np.ndarray # [machine] multiplier on CHANGEOVER
    fail_rate: np.ndarray   # [machine] breakdowns per operating hour at age 0, h0=0


def make_factory(seed: int, n_machines: int = 8) -> Factory:
    r = np.random.default_rng(seed)
    base = r.uniform(0.8, 3.0, size=(n_machines, 1)) * r.uniform(0.6, 1.5, size=(1, N_PRODUCTS))
    return Factory(n_machines, base, r.uniform(1, 20, n_machines),
                   r.uniform(0.6, 1.6, n_machines), r.uniform(0.004, 0.02, n_machines))


@dataclass
class Horizon:
    """One planning horizon: jobs, their operations, hidden true outcomes."""
    factory: Factory
    n_jobs: int
    job_product: np.ndarray    # [job]
    job_qty: np.ndarray        # [job]
    job_crew: np.ndarray       # [job]
    due: np.ndarray            # [job] due date, working minutes
    ops: list                  # per job: list of machine ids in routing order
    maint_h: np.ndarray        # [machine] hours since maintenance at horizon start
    op_feat: np.ndarray        # [n_ops, F] features known at planning time
    op_job: np.ndarray
    op_mach: np.ndarray
    op_idx: np.ndarray
    true_dur: np.ndarray       # [n_ops] realised duration incl. breakdown delay (hidden)
    true_base: np.ndarray      # [n_ops] duration without breakdown delay (hidden)

    def setup(self, m, p_prev, p_next):
        return 0.0 if (p_prev == p_next or p_prev < 0) else CHANGEOVER * self.factory.setup_scale[m]


FEATURES = ["machine", "product", "qty", "crew", "age", "maint_h", "op_idx"]


def _expected_mult(f, m, maint_h):
    return f.fail_rate[m] * (1 + 0.04 * f.age[m]) * (1 + maint_h / 60.0)


def make_horizon(factory: Factory, seed: int, n_jobs: int = 80, due_slack=(0.25, 1.0)) -> Horizon:
    r = np.random.default_rng(seed)
    f = factory
    prod = r.integers(0, N_PRODUCTS, n_jobs)
    qty = r.integers(5, 60, n_jobs)
    crew = r.integers(0, CREWS, n_jobs)
    maint_h = r.uniform(0, 120, f.n_machines)
    ops, rows = [], []
    for j in range(n_jobs):
        k = int(r.integers(2, 5))
        route = list(r.choice(f.n_machines, size=k, replace=False))
        ops.append(route)
        for i, m in enumerate(route):
            rows.append((j, m, i))
    oj, om, oi = (np.array(x) for x in zip(*rows))
    feat = np.column_stack([om, prod[oj], qty[oj], crew[oj], f.age[om], maint_h[om], oi]).astype(float)
    # hidden truth: duration = base*qty*crew*lognormal noise (+ breakdown delay)
    mean_t = f.base[om, prod[oj]] * qty[oj] * CREW_SPEED[crew[oj]]
    tb = mean_t * r.lognormal(0, 0.15, len(oj))
    rate = _expected_mult(f, om, maint_h[om]) * (tb / 60.0)
    broke = r.random(len(oj)) < 1 - np.exp(-rate)
    delay = broke * r.lognormal(np.log(90), 0.5, len(oj))
    total = tb + delay
    # due dates: slack fraction of a crude horizon length estimate
    work = np.zeros(f.n_machines)
    np.add.at(work, om, mean_t)
    est = work.max()
    job_work = np.zeros(n_jobs); np.add.at(job_work, oj, mean_t)
    due = r.uniform(*due_slack, n_jobs) * est + job_work
    return Horizon(f, n_jobs, prod, qty, crew, due, ops, maint_h, feat, oj, om, oi, total, tb)


def execute_sequences(h: Horizon, seqs, durations=None):
    """Run fixed per-machine op sequences against true durations.  Returns job completion times,
    per-machine busy time (processing only) and makespan.  seqs[m] = list of op indices."""
    d = h.true_dur if durations is None else durations
    n = len(d)
    opid = {(h.op_job[i], h.op_idx[i]): i for i in range(n)}
    end = np.full(n, np.nan)
    ptr = [0] * h.factory.n_machines
    free = np.zeros(h.factory.n_machines)
    last_p = [-1] * h.factory.n_machines
    done = 0
    while done < n:
        progressed = False
        for m, seq in enumerate(seqs):
            while ptr[m] < len(seq):
                i = seq[ptr[m]]
                j, k = h.op_job[i], h.op_idx[i]
                if k > 0:
                    pe = end[opid[(j, k - 1)]]
                    if np.isnan(pe):
                        break
                else:
                    pe = 0.0
                p = h.job_product[j]
                su = h.setup(m, last_p[m], p)
                st = max(free[m] + su, pe)
                end[i] = st + d[i]
                free[m] = end[i]; last_p[m] = p
                ptr[m] += 1; done += 1; progressed = True
        if not progressed:
            raise RuntimeError("deadlocked sequences")
    comp = np.zeros(h.n_jobs)
    np.maximum.at(comp, h.op_job, end)
    return comp, end


def dispatch(h: Horizon, rule: str, durations=None):
    """Dynamic dispatching with true durations revealed as ops complete.  rule: 'EDD' or 'FCFS'.
    Returns per-machine sequences (executed order)."""
    dd = h.true_dur if durations is None else durations
    n = len(dd)
    opid = {(h.op_job[i], h.op_idx[i]): i for i in range(n)}
    nxt = np.zeros(h.n_jobs, int)                 # next op index per job
    jready = np.zeros(h.n_jobs)
    free = np.zeros(h.factory.n_machines)
    last_p = [-1] * h.factory.n_machines
    seqs = [[] for _ in range(h.factory.n_machines)]
    left = n
    while left:
        best = None
        for j in range(h.n_jobs):
            if nxt[j] >= len(h.ops[j]):
                continue
            m = h.ops[j][nxt[j]]
            t = max(free[m] + h.setup(m, last_p[m], h.job_product[j]), jready[j])
            if best is None or t < best[0]:
                best = (t, m)
        t0, m = best
        # candidates on machine m whose job is ready by the time the machine is free
        cands = [j for j in range(h.n_jobs) if nxt[j] < len(h.ops[j]) and h.ops[j][nxt[j]] == m]
        tm = max(free[m], min(jready[j] for j in cands))
        elig = [j for j in cands if jready[j] <= tm] or cands
        key = (lambda j: (h.due[j], jready[j])) if rule == "EDD" else (lambda j: (jready[j], j))
        j = min(elig, key=key)
        i = opid[(j, nxt[j])]
        st = max(free[m] + h.setup(m, last_p[m], h.job_product[j]), jready[j])
        e = st + dd[i]
        free[m] = e; last_p[m] = h.job_product[j]; jready[j] = e
        nxt[j] += 1; seqs[m].append(i); left -= 1
    return seqs
