# LOTOSCOPE machine-learning predictability experiment.
# Predict, for each draw and number, whether the number appears, using only
# past information. Strict time-ordered split, honest baselines. Reproducible.
import csv, json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, log_loss

CSV = "data/loto_results_clean.csv"
K = 42
draws = []
with open(CSV, newline="") as f:
    for r in csv.DictReader(f):
        d = sorted(int(r[f"n{i}"]) for i in range(1, 7))
        if len(set(d)) == 6 and all(1 <= x <= 42 for x in d):
            draws.append(d)
N = len(draws)
draws = np.array(draws)
M = np.zeros((N, K), dtype=np.int8)
for i, d in enumerate(draws):
    M[i, d - 1] = 1

WARM = 100
rows, labels, tidx = [], [], []
last_seen = np.full(K, -1)
cum = np.zeros(K)
cooc = np.zeros((K, K))
for t in range(N):
    if t >= WARM:
        prev = np.where(M[t - 1] == 1)[0]
        W20 = M[max(0, t - 20):t].sum(0)
        W50 = M[max(0, t - 50):t].sum(0)
        for n in range(K):
            gap = t - last_seen[n] if last_seen[n] >= 0 else t
            pair_pull = cooc[n, prev].sum() / max(1, cum[n])
            rows.append([cum[n] / t, W20[n] / 20.0, W50[n] / 50.0,
                         min(gap, 80) / 80.0, float(n in prev), pair_pull / N])
            labels.append(int(M[t, n])); tidx.append(t)
    d = draws[t] - 1
    for a in d:
        cum[a] += 1; last_seen[a] = t
    for i in range(6):
        for j in range(i + 1, 6):
            cooc[d[i], d[j]] += 1; cooc[d[j], d[i]] += 1

X = np.array(rows); y = np.array(labels); tt = np.array(tidx)
t_tr = int(N * 0.6); t_va = int(N * 0.8)
tr = tt < t_tr; te = tt >= t_va
base = y[tr].mean()

# features live on different scales, so standardize before the linear fit
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X[tr], y[tr])
p_lr = lr.predict_proba(X[te])[:, 1]
gb = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=300,
                                    l2_regularization=1.0, random_state=0).fit(X[tr], y[tr])
p_gb = gb.predict_proba(X[te])[:, 1]

cc = np.zeros(K); cum_at = {}
for t in range(N):
    cum_at[t] = cc.copy()
    for a in draws[t] - 1: cc[a] += 1

def matched_hits(scores_by_t):
    # numbers correct in the top-6 ticket, one value per test draw
    return np.array([M[t, np.argsort(sc)[::-1][:6]].sum()
                     for t, sc in scores_by_t.items()], dtype=float)

def paired_ci(a, b=None, n=5000, seed=123):
    # bootstrap over test draws; paired when b is given (same resampled draws)
    r = np.random.default_rng(seed)
    idx = r.integers(0, len(a), size=(n, len(a)))
    stat = a[idx].mean(1) if b is None else a[idx].mean(1) - b[idx].mean(1)
    return [round(float(np.percentile(stat, 2.5)), 4),
            round(float(np.percentile(stat, 97.5)), 4)]

test_ts = np.unique(tt[te])
tt_te = tt[te]                       # draw index per test row, aligned with p_gb
rng = np.random.default_rng(7)
gb_s = {t: p_gb[tt_te == t] for t in test_ts}
fr_s = {t: cum_at[t] for t in test_ts}
rn_s = {t: rng.random(K) for t in test_ts}
gb_h, fr_h, rn_h = matched_hits(gb_s), matched_hits(fr_s), matched_hits(rn_s)

res = {
    "N": N, "examples": int(len(y)), "test_draws": int(len(test_ts)),
    "base_rate": round(float(base), 4),
    "baseline_logloss": round(float(log_loss(y[te], np.full(te.sum(), base))), 4),
    "logreg_auc": round(float(roc_auc_score(y[te], p_lr)), 4),
    "logreg_logloss": round(float(log_loss(y[te], p_lr)), 4),
    "gbt_auc": round(float(roc_auc_score(y[te], p_gb)), 4),
    "gbt_logloss": round(float(log_loss(y[te], p_gb)), 4),
    "match_gbt": round(float(gb_h.mean()), 4),
    "match_frequency": round(float(fr_h.mean()), 4),
    "match_random": round(float(rn_h.mean()), 4),
    "match_expected_random": round(6 * 6 / 42, 4),
    "match_random_ci95": paired_ci(rn_h),
    "match_frequency_ci95": paired_ci(fr_h),
    "match_freq_minus_random": round(float(fr_h.mean() - rn_h.mean()), 4),
    "match_freq_minus_random_ci95": paired_ci(fr_h, rn_h),
}
json.dump(res, open("ml_results_full.json", "w"), indent=2)
print(json.dumps(res, indent=2))
