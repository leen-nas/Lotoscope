# LOTOSCOPE statistical randomness audit of the Lebanese Loto.
# Design-correct: all p-values for the uniformity, pair, and triplet tests come
# from Monte Carlo simulation under the ACTUAL sampling design (6 of 42 drawn
# without replacement per draw, draws independent), not from asymptotic formulas
# that assume sampling with replacement. Deterministic: fixed seed 42.
import sys, csv, json, math
import numpy as np
from scipy import stats as sps
from itertools import combinations

CSV = "data/loto_results_clean.csv"
S = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
K = 42; PICK = 6

draws = []
with open(CSV, newline="") as f:
    for r in csv.DictReader(f):
        d = sorted(int(r[f"n{i}"]) for i in range(1, 7))
        if len(set(d)) == 6 and all(1 <= x <= 42 for x in d):
            draws.append([x - 1 for x in d])            # 0-based
draws = np.array(draws); N = len(draws)

# binomials for triple indexing (combinatorial number system)
C1 = np.arange(K)
C2 = C1 * (C1 - 1) // 2
C3 = C1 * (C1 - 1) * (C1 - 2) // 6
COMBOS = list(combinations(range(6), 3))                 # 20 position triples
iu = np.triu_indices(K, 1)

def incidence(d):
    M = np.zeros((d.shape[0], K), dtype=np.int64)
    np.put_along_axis(M, d, 1, axis=1)
    return M

def stats_of(d):
    M = incidence(d)
    counts = M.sum(0)
    e = d.shape[0] * PICK / K
    chi2 = float(((counts - e) ** 2 / e).sum())
    C = M.T @ M; np.fill_diagonal(C, 0)
    maxpair = int(C[iu].max())
    idx = []
    for i, j, k in COMBOS:
        a, b, c = d[:, i], d[:, j], d[:, k]              # rows sorted => a<b<c
        idx.append(C3[c] + C2[b] + C1[a])
    tc = np.bincount(np.concatenate(idx), minlength=(K*(K-1)*(K-2))//6)
    maxtri = int(tc.max())
    return chi2, maxpair, maxtri, counts, C

# ---- observed ----
chi2_obs, maxpair_obs, maxtri_obs, counts, C = stats_of(draws)
e_num = N * PICK / K
chi2_asym_p = float(sps.chi2.sf(chi2_obs, df=K - 1))
exp_pair = N * (PICK*(PICK-1)) / (K*(K-1))
sd_pair = math.sqrt(N * (PICK*(PICK-1))/(K*(K-1)) * (1 - (PICK*(PICK-1))/(K*(K-1))))
z_pair = (maxpair_obs - exp_pair) / sd_pair
# triple expectation: P(3 specific numbers all in a draw) = C(39,3)/C(42,6)
p_tri = math.comb(K-3, PICK-3) / math.comb(K, PICK)
exp_tri = N * p_tri
pc = C[iu]
pairs = sorted(zip(iu[0]+1, iu[1]+1, pc), key=lambda t: -t[2])[:8]
top_pairs = [(int(a), int(b), int(c), round(float((c-exp_pair)/sd_pair), 2)) for a, b, c in pairs]
most = [(int(n+1), int(counts[n])) for n in np.argsort(counts)[::-1][:3]]
least = [(int(n+1), int(counts[n])) for n in np.argsort(counts)[:3]]

# ---- Monte Carlo null under the real design ----
rng = np.random.default_rng(42)
chi2_null = np.empty(S); maxpair_null = np.empty(S); maxtri_null = np.empty(S)
for s in range(S):
    R = rng.random((N, K))
    d = np.sort(np.argpartition(R, PICK, axis=1)[:, :PICK], axis=1)
    chi2_null[s], maxpair_null[s], maxtri_null[s], _, _ = stats_of(d)

def mc_p(null, obs): return float((null >= obs).mean())

# ---- stability: first vs second half ----
half = N // 2
def pcs(d):
    M = incidence(d); Cx = M.T @ M; np.fill_diagonal(Cx, 0); return Cx[iu]
corr = float(np.corrcoef(pcs(draws[:half]), pcs(draws[half:]))[0, 1])

# single-number counts, first vs second half (the sharper check: do the same
# numbers stay hot/cold across the two halves?)
nc1 = incidence(draws[:half]).sum(0); nc2 = incidence(draws[half:]).sum(0)
num_corr = float(np.corrcoef(nc1, nc2)[0, 1])
top1, top2 = set(np.argsort(nc1)[::-1][:6]), set(np.argsort(nc2)[::-1][:6])
bot1, bot2 = set(np.argsort(nc1)[:6]), set(np.argsort(nc2)[:6])
_t = num_corr * math.sqrt(K - 2) / math.sqrt(1 - num_corr ** 2)
num_corr_p = float(2 * sps.t.sf(abs(_t), df=K - 2))

# ---- power analysis (single-number marginal, Bonferroni over 42) ----
p0 = PICK / K
sd_count = math.sqrt(N * p0 * (1 - p0))
z_crit = float(sps.norm.isf(0.05 / K / 2))
z_pow = float(sps.norm.isf(0.20))
min_dev_count = (z_crit + z_pow) * sd_count
min_dev_prob = min_dev_count / N

res = {
  "dataset": {"N": N, "numbers": K, "pick": PICK, "mc_sims": S, "seed": 42},
  "uniformity": {
     "expected_per_number": round(e_num, 1),
     "chi2": round(chi2_obs, 2), "df": K - 1,
     "chi2_asymptotic_p_with_replacement": round(chi2_asym_p, 4),
     "chi2_montecarlo_p_without_replacement": round(mc_p(chi2_null, chi2_obs), 4),
     "chi2_null_mean": round(float(chi2_null.mean()), 1),
     "most_drawn": most, "least_drawn": least},
  "pairs": {
     "expected": round(exp_pair, 2), "sd": round(sd_pair, 3),
     "hottest_count": maxpair_obs,
     "hottest_z_descriptive": round(z_pair, 2),
     "top_pairs": top_pairs,
     "null_mean": round(float(maxpair_null.mean()), 1),
     "null_p95": round(float(np.percentile(maxpair_null, 95)), 1),
     "familywise_p": round(mc_p(maxpair_null, maxpair_obs), 4)},
  "triplets": {
     "expected": round(exp_tri, 2),
     "hottest_count": maxtri_obs,
     "null_mean": round(float(maxtri_null.mean()), 1),
     "null_p95": round(float(np.percentile(maxtri_null, 95)), 1),
     "familywise_p": round(mc_p(maxtri_null, maxtri_obs), 4)},
  "stability_corr_firsthalf_secondhalf": round(corr, 4),
  "single_number_stability": {
     "count_corr_firsthalf_secondhalf": round(num_corr, 4),
     "corr_p_value": round(num_corr_p, 4),
     "top6_overlap": len(top1 & top2),
     "bottom6_overlap": len(bot1 & bot2)},
  "power": {
     "sd_count": round(sd_count, 2),
     "z_crit_bonferroni_42": round(z_crit, 2), "z_power_80": round(z_pow, 2),
     "min_detectable_count": round(min_dev_count, 1),
     "min_detectable_prob_points": round(min_dev_prob, 4),
     "min_detectable_relative_pct": round(100 * min_dev_prob / p0, 1)},
}
json.dump(res, open("results_full.json", "w"), indent=2)
print(json.dumps(res, indent=2))
