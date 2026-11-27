"""Phase 3: train duration/risk model on SIMULATED history; report held-out MAE + q90 coverage."""
import json, pickle
from common import *
from planner.models import DurationModel
from planner.baselines import historical_mean_per_unit

_, tr = horizons("train"); _, ca = horizons("calib"); _, te = horizons("test")
X, y = stack(tr); Xc, yc = stack(ca); Xt, yt = stack(te)
raw = DurationModel().fit(X, y)                      # no conformal shift
mdl = DurationModel().fit(X, y, Xc, yc)
f = make_factory(FACTORY_SEED)
hm = historical_mean_per_unit(X, y, f.n_machines, 5)
hist_pred = hm[Xt[:, 0].astype(int), Xt[:, 1].astype(int)] * Xt[:, 2]
mu, hi = mdl.predict(Xt); _, hi_raw = raw.predict(Xt)
out = {"label": "SIMULATION", "commit": commit(), "n_train_ops": len(y), "n_calib_ops": len(yc), "n_test_ops": len(yt),
       "MAE_gbm_min": float(np.abs(mu - yt).mean()),
       "MAE_hist_mean_per_unit_min": float(np.abs(hist_pred - yt).mean()),
       "MAE_gbm_on_non_breakdown_ops_min": float(np.abs(mu - yt)[np.concatenate([h.true_dur == h.true_base for h in te])].mean()),
       "q90_coverage_raw": float((yt <= hi_raw).mean()), "q90_coverage_conformal": float((yt <= hi).mean()),
       "target_coverage": 0.9, "conformal_shift_min": mdl.shift}
os.makedirs("results", exist_ok=True)
json.dump(out, open("results/model_metrics_SIMULATION.json", "w"), indent=2)
pickle.dump(mdl, open("/tmp/duration_model.pkl", "wb"))
print(json.dumps(out, indent=2))
