# Regenerate black-and-white figures from the full dataset. Reproducible (seed 42).
# Figure nulls use 4,000 simulations for display; reported p-values come from run.py.
import os, csv, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.makedirs("fig", exist_ok=True)
plt.rcParams.update({"font.family":"serif","font.serif":["Times New Roman","DejaVu Serif"],
    "font.size":11,"axes.edgecolor":"black","axes.linewidth":0.9,"savefig.dpi":170,"figure.dpi":170})

CSV="data/loto_results_clean.csv"; K=42; PICK=6
draws=[]
with open(CSV,newline="") as f:
    for r in csv.DictReader(f):
        d=sorted(int(r[f"n{i}"]) for i in range(1,7))
        if len(set(d))==6 and all(1<=x<=42 for x in d): draws.append([x-1 for x in d])
draws=np.array(draws); N=len(draws)
def inc(d):
    M=np.zeros((d.shape[0],K),dtype=np.int64); np.put_along_axis(M,d,1,axis=1); return M
M=inc(draws); counts=M.sum(0); e=N*PICK/K; iu=np.triu_indices(K,1)
chi2_obs=float(((counts-e)**2/e).sum())
C=M.T@M; np.fill_diagonal(C,0); obs_pair=int(C[iu].max())

# Fig 1 frequency
fig,ax=plt.subplots(figsize=(7.2,3.1))
ax.bar(np.arange(1,43),counts,color="0.35",edgecolor="black",linewidth=0.5,width=0.8)
ax.axhline(e,color="black",ls="--",lw=1.1,label=f"expected = {e:.0f}")
ax.set_xlabel("number"); ax.set_ylabel("times drawn"); ax.set_xlim(0.3,42.7)
ax.set_xticks([1,6,12,18,24,30,36,42]); ax.legend(frameon=False,loc="upper right",fontsize=9)
fig.tight_layout(); fig.savefig("fig/fig1_frequency.png"); plt.close(fig)

# Monte Carlo nulls (chi2 + max pair)
S=4000; rng=np.random.default_rng(42); chi2_null=np.empty(S); mp=np.empty(S)
for s in range(S):
    R=rng.random((N,K)); d=np.sort(np.argpartition(R,PICK,axis=1)[:,:PICK],axis=1)
    Ms=inc(d); c=Ms.sum(0); chi2_null[s]=((c-e)**2/e).sum()
    Cs=Ms.T@Ms; np.fill_diagonal(Cs,0); mp[s]=Cs[iu].max()

# Fig 2 pair MC
p95=np.percentile(mp,95)
fig,ax=plt.subplots(figsize=(7.2,3.1))
ax.hist(mp,bins=np.arange(mp.min()-0.5,mp.max()+2.5,1),color="0.75",edgecolor="black",linewidth=0.5)
ax.axvline(obs_pair,color="black",lw=2.0,label=f"observed hottest pair = {obs_pair}")
ax.axvline(p95,color="black",ls=":",lw=1.3,label=f"95th percentile = {p95:.0f}")
ax.set_xlabel("largest pair count across 861 pairs (fair-lottery simulations)")
ax.set_ylabel("simulations"); ax.legend(frameon=False,fontsize=9)
fig.tight_layout(); fig.savefig("fig/fig2_montecarlo.png"); plt.close(fig)

# Fig 3 stability
half=N//2
def pcs(d):
    Mm=inc(d); Cx=Mm.T@Mm; np.fill_diagonal(Cx,0); return Cx[iu]
pa,pb=pcs(draws[:half]),pcs(draws[half:]); corr=np.corrcoef(pa,pb)[0,1]
fig,ax=plt.subplots(figsize=(4.4,4.0))
ax.scatter(pa,pb,s=9,color="0.4",edgecolor="none",alpha=0.6)
lim=[min(pa.min(),pb.min())-1,max(pa.max(),pb.max())+1]
ax.plot(lim,lim,color="black",lw=0.8,ls="--")
ax.set_xlabel("pair count, first half"); ax.set_ylabel("pair count, second half")
ax.set_title(f"correlation = {corr:.3f}",fontsize=10); ax.set_xlim(lim); ax.set_ylim(lim)
fig.tight_layout(); fig.savefig("fig/fig3_stability.png"); plt.close(fig)

# Fig 4 ML
ml=json.load(open("ml_results_full.json"))
labels=["Random\n(simulated)","Gradient-boosted\ntrees","Most-frequent\nheuristic"]
vals=[ml["match_random"],ml["match_gbt"],ml["match_frequency"]]
fig,ax=plt.subplots(figsize=(5.4,3.3))
bars=ax.bar(labels,vals,color=["0.8","0.45","0.6"],edgecolor="black",linewidth=0.7,width=0.6)
ax.axhline(ml["match_random"],color="black",ls="--",lw=1.0)
for b,v in zip(bars,vals): ax.text(b.get_x()+b.get_width()/2,v+0.02,f"{v:.2f}",ha="center",fontsize=10)
ax.set_ylabel("numbers matched per ticket\n(out of 6)"); ax.set_ylim(0,1.15)
fig.tight_layout(); fig.savefig("fig/fig4_ml.png"); plt.close(fig)

# Fig 5 chi-square null (design-correct uniformity test)
p95c=np.percentile(chi2_null,95)
fig,ax=plt.subplots(figsize=(7.2,3.1))
ax.hist(chi2_null,bins=40,color="0.75",edgecolor="black",linewidth=0.4)
ax.axvline(chi2_obs,color="black",lw=2.0,label=f"observed $\\chi^2$ = {chi2_obs:.1f}")
ax.axvline(p95c,color="black",ls=":",lw=1.3,label=f"95th percentile = {p95c:.1f}")
ax.set_xlabel("$\\chi^2$ uniformity statistic (fair-lottery simulations, without replacement)")
ax.set_ylabel("simulations"); ax.legend(frameon=False,fontsize=9)
fig.tight_layout(); fig.savefig("fig/fig5_chi2.png"); plt.close(fig)

print("figs done | chi2_obs %.1f null_mean %.1f p95 %.1f | pair obs %d p95 %.0f | stability %.3f"
      % (chi2_obs, chi2_null.mean(), p95c, obs_pair, p95, corr))
