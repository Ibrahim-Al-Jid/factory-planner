import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))  # all relative paths (results/) resolve from repo root
import numpy as np
from sim.factory_sim import make_factory, make_horizon

FACTORY_SEED = 1234
SPLITS = {"train": range(1000, 1060), "calib": range(2000, 2020),
          "val": range(3000, 3012), "test": range(10000, 10030)}

def commit():
    try:
        c = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=os.path.dirname(__file__) + "/..").decode().strip()
        d = subprocess.check_output(["git", "status", "--porcelain", "--", "sim", "src", "scripts"], cwd=os.path.dirname(__file__) + "/..").decode().strip()
        return c + ("+dirty" if d else "")
    except Exception:
        return "unknown"

def horizons(split, n_jobs=80):
    f = make_factory(FACTORY_SEED)
    return f, [make_horizon(f, s, n_jobs) for s in SPLITS[split]]

def stack(hs):
    return np.vstack([h.op_feat for h in hs]), np.concatenate([h.true_dur for h in hs])

def hardware():
    try:
        cpu = [l for l in open("/proc/cpuinfo") if l.startswith("model name")][0].split(":")[1].strip()
    except Exception:
        cpu = "unknown"
    return f"{cpu}; {os.cpu_count()} logical CPU(s) visible; CP-SAT workers=1"
