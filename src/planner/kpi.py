import numpy as np

def kpis(h, comp, end):
    late = comp > h.due
    tard = np.maximum(comp - h.due, 0)
    busy = np.zeros(h.factory.n_machines)
    np.add.at(busy, h.op_mach, h.true_dur)
    mk = float(comp.max())
    return {"late_jobs": int(late.sum()), "late_pct": 100.0 * late.mean(),
            "total_tardiness": float(tard.sum()), "makespan": mk,
            "utilisation_pct": 100.0 * float(busy.sum() / (h.factory.n_machines * mk))}
