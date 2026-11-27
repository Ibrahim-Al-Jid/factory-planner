"""Duration + risk model: gradient boosting (mean) and quantile q90 with split-conformal (CQR) correction."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as HGB


class DurationModel:
    def __init__(self, q=0.9, seed=0):
        kw = dict(max_iter=300, learning_rate=0.05, random_state=seed, categorical_features=[0, 1, 3])
        self.mean = HGB(**kw)
        self.qhi = HGB(loss="quantile", quantile=q, **kw)
        self.q = q; self.shift = 0.0

    def fit(self, X, y, Xcal=None, ycal=None):
        self.mean.fit(X, y); self.qhi.fit(X, y)
        if Xcal is not None:
            sc = np.sort(ycal - self.qhi.predict(Xcal))
            k = int(np.ceil((len(sc) + 1) * self.q)) - 1
            self.shift = float(sc[min(k, len(sc) - 1)])
        return self

    def predict(self, X):
        mu = np.maximum(self.mean.predict(X), 1.0)
        hi = np.maximum(self.qhi.predict(X) + self.shift, mu)
        return mu, hi

    def planned(self, X, k):
        mu, hi = self.predict(X)
        return mu + k * (hi - mu)
