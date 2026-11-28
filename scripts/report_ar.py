"""Phase 5 (SIMULATION demo): Arabic plan report for one simulated horizon (the what-if page is NOT implemented).
Uses the GBM q90 duration as the promise-safe estimate.  Output: results/report_ar_SIMULATION.md  (text, no real data)."""
from common import *
from planner.models import DurationModel
from planner.solver import solve
from sim.factory_sim import execute_sequences

f, tr = horizons("train"); _, ca = horizons("calib"); _, te = horizons("test")
X, y = stack(tr); Xc, yc = stack(ca)
mdl = DurationModel().fit(X, y, Xc, yc)
h = te[0]
planned = mdl.planned(h.op_feat, 0.5)
seqs, st, _ = solve(h, planned, 5.0)
mu, hi = mdl.predict(h.op_feat)
# expected completion per job under mean durations / safe completion under q90 durations, same machine order
c_mu, _ = execute_sequences(h, seqs, durations=mu)
c_hi, _ = execute_sequences(h, seqs, durations=hi)
L = ["# تقرير الخطة (محاكاة SIMULATION، ليست بيانات مصنع حقيقي)\n",
     f"عدد الأوامر: {h.n_jobs}، عدد الماكينات: {h.factory.n_machines}. الوحدة: دقائق عمل.\n",
     "| أمر | موعد التسليم | الإنجاز المتوقع | الإنجاز مع هامش أمان (تقديرات q90 للعمليات، ليس احتمالاً مُقاساً) | الحالة |", "|---|---|---|---|---|"]
for j in np.argsort(h.due)[:15]:
    s = "في الموعد" if c_hi[j] <= h.due[j] else ("خطر تأخير" if c_mu[j] <= h.due[j] else "متأخر")
    L.append(f"| {j} | {h.due[j]:.0f} | {c_mu[j]:.0f} | {c_hi[j]:.0f} | {s} |")
L += ["", "ملاحظة: صفحة \"هل أستطيع أن أعد بهذا الموعد؟\" لم تُنفَّذ بعد (مجرد خطة في PLAN.md)."]
L += ["", "تحذير: الأرقام تأتي من مُحاكي ولا تدل على أي مصنع حقيقي. التقدير الآمن يعتمد على نموذج لم يُختبر على بيانات حقيقية."]
open("results/report_ar_SIMULATION.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L[:12]))
